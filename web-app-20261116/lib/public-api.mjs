import {estimate, sizeBand, validateSnapshot} from '../public/model.js';

export const API_VERSION = '1.0.0';
const MAX_BODY_BYTES = 4096;
const FIELDS = ['state', 'month', 'home_type', 'area_sqft'];
export const LIMITATIONS = [
  'This is a monthly planning estimate, not measured electricity use or a guaranteed bill.',
  'Household factors come from annual RECS 2020 records and are assumed to apply month to month.',
  'Monthly household accuracy and prediction intervals have not been established.',
  'Homes of the same type within the same size band share a factor; exact floor area is not continuously modelled.'
];

class ApiError extends Error {
  constructor(status, code, message, details) { super(message); Object.assign(this,{status,code,details}); }
}
function selectSnapshot(primary, fallback) {
  for (const [source, raw] of [['active',primary],['fallback',fallback]]) {
    try { return {data:validateSnapshot(typeof raw === 'string' ? JSON.parse(raw) : raw),source}; }
    catch { /* A rejected active snapshot must never generate an estimate. */ }
  }
  return null;
}
function parseInput(raw, data, query=false) {
  if (!raw || Array.isArray(raw) || typeof raw !== 'object' || Object.keys(raw).some(k=>!FIELDS.includes(k)))
    throw new ApiError(422,'invalid_input','Provide only state, month, home_type and area_sqft.');
  for (const k of FIELDS) if (!Object.hasOwn(raw,k)) throw new ApiError(422,'invalid_input',`Missing required field: ${k}.`);
  const input={...raw};
  if (query) for (const k of ['home_type','area_sqft']) {
    if (!/^\d+(\.\d+)?$/.test(input[k])) throw new ApiError(422,'invalid_input',`${k} must be a number.`);
    input[k]=Number(input[k]);
  }
  if (typeof input.state!=='string'||!Object.hasOwn(data.states,input.state)) throw new ApiError(422,'invalid_state','Choose a supported uppercase state code (or DC).');
  if (typeof input.month!=='string'||!data.metadata.estimate_months.includes(input.month)) throw new ApiError(422,'unsupported_month','Choose a month available in this saved snapshot.',{available_months:data.metadata.estimate_months});
  if (!Number.isInteger(input.home_type)||!Object.hasOwn(data.home_types,input.home_type)) throw new ApiError(422,'invalid_home_type','home_type must be an integer from the options endpoint.');
  try {sizeBand(input.area_sqft,data.size_bands);} catch {throw new ApiError(422,'invalid_area','area_sqft must be a number between 200 and 15000, describing one home or apartment.');}
  return input;
}
async function readBody(request) {
  if (!/^application\/json(?:\s*;|$)/i.test(request.headers.get('content-type')||'')) throw new ApiError(415,'unsupported_media_type','Send Content-Type: application/json.');
  const length=request.headers.get('content-length');
  if (length && (!/^\d+$/.test(length)||Number(length)>MAX_BODY_BYTES)) throw new ApiError(413,'request_too_large','Request body exceeds 4096 bytes.');
  const reader=request.body?.getReader(); if(!reader)throw new ApiError(400,'invalid_json','Send a JSON object.');
  const parts=[];let size=0;
  try {
    while(true){const {value,done}=await reader.read();if(done)break;size+=value.byteLength;
      if(size>MAX_BODY_BYTES){await reader.cancel();throw new ApiError(413,'request_too_large','Request body exceeds 4096 bytes.');}parts.push(value);}
  } finally {reader.releaseLock();}
  const body=new Uint8Array(size);let offset=0;for(const p of parts){body.set(p,offset);offset+=p.length;}
  try{return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(body));}
  catch{throw new ApiError(400,'invalid_json','The request must contain valid UTF-8 JSON.');}
}
function dataInfo(selected) {
  const d=selected.data;
  return {snapshot_date:d.snapshot_date,snapshot_source:selected.source,
    latest_eia_observation:d.metadata.latest_eia_observation,recs_year:2020,
    forecast_method:d.metadata.forecast_method,source_db_sha256:d.source_db_sha256,
    monthly_household_accuracy_validated:false};
}
export function createApiHandler(primary, fallback, spec) {
  // Validate once when the Worker isolate starts. Requests cannot mutate this snapshot.
  const selected=selectSnapshot(primary,fallback);
  return async function handle(request) {
    const requestId=crypto.randomUUID();
    const headers={'Content-Type':'application/json; charset=utf-8','Access-Control-Allow-Origin':'*',
      'Access-Control-Allow-Methods':'GET, POST, OPTIONS','Access-Control-Allow-Headers':'Content-Type',
      'Access-Control-Expose-Headers':'X-Request-Id','X-Request-Id':requestId,
      'X-Content-Type-Options':'nosniff','Cache-Control':'no-store'};
    const respond=(body,status=200,extra={})=>new Response(JSON.stringify(body),{status,headers:{...headers,...extra}});
    try {
      const path=new URL(request.url).pathname.replace(/\/$/,'');
      const methods=path==='/api/v1/estimate'?['GET','POST']:['GET'];
      if(!['/api/v1/estimate','/api/v1/options','/api/v1/health','/api/openapi.json'].includes(path))throw new ApiError(404,'not_found','API route not found. See /developers.html.');
      if(request.method==='OPTIONS')return new Response(null,{status:204,headers:{...headers,'Access-Control-Max-Age':'86400','Allow':[...methods,'OPTIONS'].join(', ')}});
      if(!methods.includes(request.method))return respond({error:{code:'method_not_allowed',message:'Method is not supported for this endpoint.'},request_id:requestId},405,{'Allow':[...methods,'OPTIONS'].join(', ')});
      if(path==='/api/openapi.json')return respond(spec);
      if(!selected)throw new ApiError(503,'snapshot_unavailable','No validated data snapshot is available. Please try again later.');
      const data=selected.data,provenance=dataInfo(selected);
      if(path==='/api/v1/health')return respond({api_version:API_VERSION,status:selected.source==='fallback'?'degraded':'ok',...provenance});
      if(path==='/api/v1/options')return respond({api_version:API_VERSION,states:data.states,
        months:data.metadata.estimate_months,home_types:data.home_types,area_sqft:{minimum:200,maximum:15000,description:'Floor area of the individual home or apartment, not the whole building.'},
        size_bands:data.size_bands,provenance,limitations:LIMITATIONS});
      let raw;
      if(request.method==='GET'){
        const params=new URL(request.url).searchParams;raw={};
        for(const [key,value]of params){if(Object.hasOwn(raw,key))throw new ApiError(422,'invalid_input','Repeated query parameters are not supported.');raw[key]=value;}
      }else raw=await readBody(request);
      const input=parseInput(raw,data,request.method==='GET');
      const profile=data.profiles[`${input.state}|${input.home_type}|${sizeBand(input.area_sqft,data.size_bands)}`];
      if(profile.unavailable)throw new ApiError(422,'insufficient_survey_support','Too few comparable survey homes; no estimate is returned.',{matching_attempts:profile.matching_attempts});
      const r=estimate(data,input.state,input.month,input.home_type,input.area_sqft);
      return respond({api_version:API_VERSION,request_id:requestId,input,
        estimate:{monthly_kwh:r.estimate_kwh,rounded_monthly_kwh:Math.round(r.estimate_kwh),
          state_account_kwh:r.account_kwh,unit:'kWh',purpose:'planning_estimate',prediction_interval:null},
        support:{home_type:data.home_types[input.home_type],size_band:r.size_band,level:r.level,
          geography:r.geography,sample_n:r.sample_n,effective_n:r.effective_n,survey_weights_applied:true,
          matching_attempts:r.matching_attempts},
        calculation:r.calculation,provenance:{...provenance,forecast_input_cutoff:r.latest_observation_month},limitations:LIMITATIONS});
    } catch(error) {
      if(error instanceof ApiError)return respond({error:{code:error.code,message:error.message,...(error.details?{details:error.details}:{})},request_id:requestId},error.status);
      return respond({error:{code:'internal_error',message:'The estimate could not be generated.'},request_id:requestId},500);
    }
  };
}
