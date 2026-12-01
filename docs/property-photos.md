# Optional property photos — December 1, 2026

## Customer workflow

1. On Estimate, select the state and month.
2. Under “What kind of home?”, choose an existing photo or use Take photo on a supported phone.
3. Select the home type yourself and enter the floor area of your own unit.
4. Read the estimate with the photo beside it. Compare this home carries its photo to Home A.
5. Add a different image to Home B, or change/remove either comparison image independently.

## Engineering

- `public/home-photo.js`: accepts nonempty JPEG/PNG/WebP images up to 10 MiB; browser decoding rejects corrupt images. Canvas resizes to at most 1,400 pixels on the longest edge and creates a JPEG preview without copying original file metadata.
- Photo references are in JavaScript memory only. No image upload endpoint, external image service, browser storage or model inference is used. Reload clears all photos.
- Each picker tracks pending selection revisions so a slow decode cannot restore a removed or superseded photo.
- `app.js` and `compare.js` share the picker and renderer. The estimate/photo handoff copies the immutable preview reference; replacing or removing Home A does not mutate the original picker or Home B.
- State, month, home type and floor area remain the only calculation inputs. `model.js`, forecast snapshots, survey matching and the API are unchanged.
- Original photos are not in JSON reports. A user-initiated print may include the displayed thumbnail.

## Executed checks

- Existing parity/contract/final checks passed: 3,366 Python parity cases, 408 unsupported groups, and the API/household evidence tests (26 passed).
- Accepted JPG/PNG/WebP; rejected SVG/HEIC, empty files and over-limit files.
- Browser upload rendered the image. The same 1,800 sq ft Massachusetts detached profile remained at 653 kWh before and after upload.
- Manual type and area changes remained functional with a photo: a 1,000 sq ft Massachusetts apartment in a 5+ unit building gave 429 kWh in December 2026.
- Compare this home copied the photo to Home A only. Removing it there left the original estimate photo intact and the numeric output unchanged.
- Reload removed the photo. Desktop and mobile layouts had no horizontal overflow.
- Actual phone-camera hardware was not exercised; the capture input requests the rear-facing camera where the browser supports it, otherwise the platform file picker is used.

Test images were local demonstration fixtures, not photos submitted by real customers.
