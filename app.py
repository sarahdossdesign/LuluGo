import streamlit as st
import requests, hmac, os, base64, html
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageOps
from urllib.parse import quote_plus

st.set_page_config(page_title='LuluGo | See yourself there', layout='wide')
st.markdown('''<style>
.block-container{max-width:1120px;padding:1.4rem 1.2rem 2rem} h1{letter-spacing:-.045em;line-height:1.05} [data-testid="stForm"]{border:0;padding:0} .stFormSubmitButton button{min-height:48px;font-weight:700} .hero{width:100%;height:clamp(280px,55vh,510px);object-fit:cover;border-radius:4px} @media(max-width:700px){.hero{height:200px}.block-container{padding:1rem!important}[data-testid="stHorizontalBlock"]{flex-wrap:wrap}[data-testid="stColumn"]{min-width: min(100%,260px)!important}}
.campaign{position:relative;overflow:hidden;border-radius:4px;background:#e8e2d8}.campaign .hero{display:block;height:clamp(340px,65vh,650px);object-position:center 42%;margin:0}.campaign.result .hero{object-fit:contain;background:#f4f1ed}.campaign-copy{position:absolute;bottom:0;left:0;right:0;padding:42px 24px 24px;background:linear-gradient(transparent,rgba(0,0,0,.72));color:white}.campaign-copy strong{font-size:clamp(24px,3vw,42px);line-height:1.1;display:block;letter-spacing:-.04em}.campaign-copy small{font-size:12px;letter-spacing:.13em}.loading-cover{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:rgba(22,20,18,.72);color:white;padding:24px;backdrop-filter:blur(5px)}.loading-ring{width:48px;height:48px;border:3px solid #ffffff55;border-top-color:#fff;border-radius:50%;animation:spin 1.1s linear infinite;margin-bottom:20px}@keyframes spin{to{transform:rotate(360deg)}}.loading-cover strong{font-size:26px;line-height:1.15}.loading-cover p{font-size:14px;margin-top:12px}@media(max-width:700px){.campaign .hero{height:340px}.campaign.result .hero{height:auto;max-height:70vh}}@media(prefers-reduced-motion:reduce){.loading-ring{animation:none}}

.campaign .hero{object-fit:contain;background:#f4f1ed}.campaign.inspiration .hero{height:auto;aspect-ratio:3/2;object-fit:contain}.campaign.inspiration .campaign-zoom[open] .hero{aspect-ratio:auto;height:auto}.campaign-zoom{margin:0}.campaign-zoom summary{display:block;cursor:zoom-in;list-style:none;position:relative}.campaign-zoom summary::-webkit-details-marker{display:none}.campaign-zoom summary:focus-visible{outline:3px solid #D31334;outline-offset:2px}.campaign-zoom .zoom-hint{position:absolute;right:12px;bottom:12px;background:rgba(20,20,20,.75);color:white;border-radius:20px;padding:6px 12px;font-size:12px}.campaign-zoom[open] summary{cursor:zoom-out;overflow:auto;max-height:75vh}.campaign-zoom[open] .hero{width:180%;max-width:none;height:auto;max-height:none;object-fit:initial}.campaign-zoom[open] .zoom-hint{display:none}.zoom-note{font-size:12px;padding:6px 10px;color:#444;background:#f4f1ed}.campaign-zoom:not([open]) .zoom-note{display:none}
</style>''',unsafe_allow_html=True)
st.markdown('**lulugo.** &nbsp; | &nbsp; THE TRAVEL EDIT')
CAT={
'Womenswear':{'Explore':('Align Tank Top','Dance Studio Mid-Rise Pant','Cityverse Sneaker'),'Travel':('Define Jacket Nulu','Align High-Rise Pant','Cityverse Sneaker'),'Yoga':('Align Tank Top','Align High-Rise Pant'),'Run':('Swiftly Tech Short-Sleeve Shirt','Hotty Hot High-Rise Short','Blissfeel Running Shoe'),'Relax':('Scuba Oversized Half-Zip Hoodie','Groove High-Rise Flared Pant','Cityverse Sneaker')},
'Menswear':{'Explore':('Fundamental T-Shirt','ABC Classic-Fit Trouser','Cityverse Sneaker'),'Travel':('Sojourn Jacket','ABC Jogger','Cityverse Sneaker'),'Yoga':('License to Train Tank','Pace Breaker Short'),'Run':('Metal Vent Tech Short-Sleeve Shirt','Pace Breaker Short','Beyondfeel Running Shoe'),'Relax':('Steady State Hoodie','ABC Jogger','Cityverse Sneaker')}}
PALETTES={'Neutrals':'black, ivory and taupe','Coastal':'white and navy','Earth tones':'olive, brown and cream','Monochrome':'black and charcoal','Colour pop':'navy and vivid blue'}
def render_campaign(slot, state='hero', image=None, place=''):
    asset=Path(__file__).with_name('hero.jpg')
    raw=image if image is not None else (asset.read_bytes() if asset.exists() else None)
    mime='image/png' if raw and raw.startswith(b'\x89PNG') else 'image/webp' if raw and raw.startswith(b'RIFF') else 'image/jpeg'
    picture=f'<img class="hero" alt="Travel styling preview" src="data:{mime};base64,{base64.b64encode(raw).decode()}">' if raw else '<div class="hero"></div>'
    overlay=''
    if state=='hero':
        overlay='' # Campaign headline is already embedded in the new hero photograph.
    elif state=='loading':
        overlay='<div class="loading-cover" role="status"><div class="loading-ring"></div><strong>Your next adventure<br>is taking shape.</strong><p>Styling your lululemon look for '+html.escape(place)+'.<br>Creating your high-quality image may take a few minutes.</p></div>'
    if state != 'loading' and raw:
        picture = f'<details class="campaign-zoom"><summary aria-label="Zoom image">{picture}<span class="zoom-hint">＋ Zoom image</span></summary><div class="zoom-note">Scroll to explore the enlarged image. Click the image again to close.</div></details>'
    css_state = "inspiration" if state == "hero" else state
    slot.markdown(f'<div class="campaign {css_state}">{picture}{overlay}</div>',unsafe_allow_html=True)

left,right=st.columns(2,gap='large')
with left:
    visual=st.empty()
    details=st.container()
    previous=st.session_state.get('result')
    if previous: render_campaign(visual,'result',previous[0],previous[1])
    else: render_campaign(visual)
with right:
    st.title('See yourself there.')
    st.write('Your destination. Your lululemon wardrobe. You.')
    with st.form('personal'):
        destination=st.text_input('Where are you going?',placeholder='Lisbon, Portugal',max_chars=120)
        a,b=st.columns(2)
        category=a.selectbox('Shop',['Womenswear','Menswear'])
        activity=b.selectbox('What will you do?',['Explore','Travel','Yoga','Run','Relax'])
        palette=st.selectbox('Colour story',list(PALETTES))
        photo=st.file_uploader('Upload your photo — see yourself in the look',type=['jpg','jpeg','png','webp'])
        st.caption('Use a clear, clothed, full-body photo. Required for personalized styling.')
        consent=st.checkbox('I am an adult, this is my photo, and I consent to sending it to Ideogram, where it may be stored.')
        entered=st.text_input('Demo access code',type='password')
        submitted=st.form_submit_button('See myself there',type='primary',use_container_width=True)

def secret(name):
    try: return str(st.secrets.get(name,os.getenv(name,'')))
    except Exception: return os.getenv(name,'')

def generate(source,prompt,key):
    # Documented legacy V3 remix supports both source and character reference.
    r=requests.post('https://api.ideogram.ai/v1/ideogram-v3/remix',headers={'Api-Key':key},data={'prompt':prompt,'image_weight':'35','style_type':'REALISTIC','rendering_speed':'QUALITY','magic_prompt':'OFF','num_images':'1'},files=[('image',('source.jpg',source,'image/jpeg')),('character_reference_images',('person.jpg',source,'image/jpeg'))],timeout=(15,300))
    if not r.ok:
        # Avoid displaying raw responses that might contain sensitive data.
        raise RuntimeError(f'Ideogram HTTP {r.status_code}. '+{400:'Request rejected.',401:'Check API key.',403:'Check model access or API key.',402:'Check API credits.',422:'Image or request parameters rejected.',429:'Rate limit reached.'}.get(r.status_code,'Please try again later.'))
    result=r.json()['data'][0]
    if result.get('is_image_safe') is False: raise RuntimeError('Image was not returned after safety review.')
    response=requests.get(result['url'],timeout=40); response.raise_for_status()
    with Image.open(BytesIO(response.content)) as im:
        out=BytesIO(); im.verify(); return response.content

if submitted:
    access,key=secret('DEMO_PASSWORD'),secret('IDEOGRAM_API_KEY')
    if not destination.strip() or not photo or not consent: st.error('Enter your destination, upload your photo and confirm consent.')
    elif not access or not hmac.compare_digest(entered.encode(),access.encode()): st.error('Enter the correct demo access code.')
    elif not key: st.error('Ideogram API key is missing in Streamlit Secrets.')
    elif st.session_state.get('count',0)>=5: st.error('Demo limit reached for this session.')
    else:
        try:
            if photo.size>10*1024*1024: raise ValueError('Choose a photo under 10 MB.')
            with Image.open(photo) as im:
                im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((2400,2400)); buf=BytesIO(); im.save(buf,'JPEG',quality=97,subsampling=0); source=buf.getvalue()
            pieces=CAT[category][activity]
            prompt=f'Photorealistic full-body premium travel fashion editorial of the SAME adult person from the supplied source and character reference photograph, in {destination}. Preserve their recognizable face, hair, skin tone, age and natural body proportions. Replace their existing outfit entirely with these lululemon products only: '+', '.join(pieces)+f'. Coordinated palette: {PALETTES[palette]}. Activity: {activity}. Recognizable destination scenery, realistic fabric weave and seams, natural skin texture, sharp eyes, accurate anatomy, premium fashion campaign photography, soft natural daylight, full-body head-to-toe editorial composition. No other brands, no additional visible garments or accessories, no invented logos. For yoga show bare feet. Keep the face clearly visible.'
            render_campaign(visual,'loading',place=destination)
            result=generate(source,prompt,key)
            st.session_state.count=st.session_state.get('count',0)+1
            st.session_state.result=(result,destination,pieces)
        except RuntimeError as e: st.error(str(e))
        except (ValueError,OSError,KeyError,IndexError,requests.RequestException): st.error('Could not complete the image. Check your photo format or connection and try again.')
# Restore the previous image on failure; replace the hero on success.
with details:
    if 'result' in st.session_state:
        result,place,pieces=st.session_state.result
        render_campaign(visual,'result',result,place)
        st.markdown('**Your look in '+html.escape(place)+'**')
        st.caption('Shop the look · '+' · '.join(pieces))
        for name in pieces:
            st.markdown(f'[{name}](https://shop.lululemon.com/search?Ntt={quote_plus(name)})')
        st.download_button('Save my look',result,'lulugo-my-look.png' if result.startswith(b'\x89PNG') else 'lulugo-my-look.webp' if result.startswith(b'RIFF') else 'lulugo-my-look.jpg','image/png' if result.startswith(b'\x89PNG') else 'image/webp' if result.startswith(b'RIFF') else 'image/jpeg',use_container_width=True)
        if st.button('Clear my look'): st.session_state.pop('result',None); st.rerun()
    else:
        render_campaign(visual)
        st.caption('Pack less. Experience more. · Powered by Ideogram')
st.caption('Independent concept. AI styling preview, not a fit guarantee. Product families are curated; colours, availability and garment details are not verified live. Links open product searches.')
