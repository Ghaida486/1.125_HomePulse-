/** Decorative home illustrations. Survey categories and calculations stay in model.js. */
export const HOME_CHOICES = [
  {kind:2, title:'Detached', detail:'No shared walls'},
  {kind:3, title:'Townhouse', detail:'Shared walls'},
  {kind:4, title:'Apartment', detail:'2–4 units in building'},
  {kind:5, title:'Apartment', detail:'5+ units in building'},
  {kind:1, title:'Mobile home', detail:'Manufactured home'},
];

export function homeArt(kind) {
  const window=(x,y,w=15,h=20)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="2" fill="#a6efdb"/><path d="M${x+w/2} ${y}v${h}" stroke="#357c78"/>`;
  let building;
  if(Number(kind)===5){
    building=`<path d="m70 44 83-17 34 20v151l-34 19-83-18Z" fill="#1b3b4b" stroke="#5c9096"/><path d="m153 27 34 20v151l-34 19Z" fill="#112e3c"/><path d="M70 44h83v173l-83-18Z" fill="#315865"/><path d="m65 43 88-20 39 23-40 12Z" fill="#72dec2"/>${[65,102,139].map(y=>[84,118].map(x=>window(x,y,18,23)).join('')).join('')}<path d="M110 183h22v29l-22-3Z" fill="#102733"/><path d="m165 69 11-6v23l-11 6Zm0 38 11-6v23l-11 6Zm0 38 11-6v23l-11 6Z" fill="#568f96"/>`;
  }else if(Number(kind)===4){
    building=`<path d="M54 87h120v108H54Z" fill="#315865" stroke="#5c9096"/><path d="m174 87 32-17v109l-32 16Z" fill="#193b4a"/><path d="m42 87 79-51 98 34-44 27Z" fill="#74dfc3"/><path d="m121 36 98 34-44 27Z" fill="#398d81"/>${[107,151].map(y=>[70,131].map(x=>window(x,y,24,27)).join('')).join('')}<path d="M103 153h18v42h-18Z" fill="#122c38"/><path d="M52 143h122" stroke="#83c4bd"/>`;
  }else if(Number(kind)===3){
    building=`<path d="M35 103h83v91H35Zm83-27h82v118h-82Z" fill="#315865" stroke="#5c9096"/><path d="m200 76 25 16v91l-25 11Z" fill="#183b49"/><path d="m24 104 53-46 52 46-11 10-41-35-42 35Z" fill="#7ce7c9"/><path d="m109 77 49-46 52 46-11 11-41-35-40 35Z" fill="#56b6a5"/>${window(47,122,22,25)}${window(88,122,19,25)}${window(132,98,22,25)}${window(170,98,18,25)}${window(170,149,18,25)}<path d="M75 162h21v32H75Zm58-13h23v45h-23Z" fill="#132e3b"/>`;
  }else if(Number(kind)===1){
    building=`<path d="M33 115h164v71H33Z" fill="#315865" stroke="#5c9096"/><path d="m197 115 28-15v70l-28 16Z" fill="#193a49"/><path d="m23 115 27-26h155l28 12-36 19Z" fill="#76e1c3"/><path d="M40 187v12m149-12v12" stroke="#719e9e" stroke-width="7"/>${window(48,130,35,27)}${window(140,130,35,27)}<path d="M101 131h23v55h-23Z" fill="#142e39"/><path d="M98 188h30v8H98Z" fill="#77a19d"/>`;
  }else{
    building=`<path d="M47 102 130 54 211 98v76l-81 35-83-35Z" fill="#244b5b" stroke="#5c9096"/><path d="m130 54 81 44v76l-81 35Z" fill="#183a49"/><path d="m34 103 96-77 95 71-95-49Z" fill="#7ce7c9"/><path d="m130 48 95 49-95-71Z" fill="#3f998c"/><path d="m47 102 83 43 81-47" stroke="#689e9d" fill="none"/><path d="m67 115 23 12v27l-23-12zm94 14 25-12v28l-25 12Z" fill="#a6efdb"/><path d="m103 160 18 9v35l-18-8Z" fill="#102733"/><path d="M181 56V32l18 9v28" fill="#4c7b85"/>`;
  }
  return `<svg viewBox="0 0 260 240" fill="none" aria-hidden="true" focusable="false"><ellipse cx="130" cy="204" rx="110" ry="24" fill="#2c7d6d" opacity=".13"/>${building}<path d="M25 191v-21m0 9-8-8m8 14 7-7" stroke="#5f9d87" stroke-width="3" stroke-linecap="round"/></svg>`;
}

export function mountHomeChoices(container,onChoose) {
  for(const choice of HOME_CHOICES){
    const button=document.createElement('button');
    button.type='button';button.className='home-choice';button.dataset.kind=String(choice.kind);
    button.setAttribute('aria-pressed','false');
    button.setAttribute('aria-label',`${choice.title}: ${choice.detail}`);
    button.innerHTML=`${homeArt(choice.kind)}<strong>${choice.title}</strong><span>${choice.detail}</span>`;
    button.addEventListener('click',()=>onChoose(choice.kind));container.append(button);
  }
}

export function selectHomeChoice(container,kind) {
  container.querySelectorAll('.home-choice').forEach(button=>button.setAttribute('aria-pressed',String(Number(button.dataset.kind)===Number(kind))));
}
