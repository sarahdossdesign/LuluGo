import streamlit as st
import requests, hmac, os, base64
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageOps
from urllib.parse import quote_plus

st.set_page_config(page_title='LuluGo | See yourself there', layout='wide')
st.markdown('''<style>
.block-container{max-width:1120px;padding:1.4rem 1.2rem 2rem} h1{letter-spacing:-.045em;line-height:1.05} [data-testid="stForm"]{border:0;padding:0} .stFormSubmitButton button{min-height:48px;font-weight:700} .hero{width:100%;height:clamp(280px,55vh,510px);object-fit:cover;border-radius:4px} @media(max-width:700px){.hero{height:200px}.block-container{padding:1rem!important}[data-testid="stHorizontalBlock"]{flex-wrap:wrap}[data-testid="stColumn"]{min-width: min(100%,260px)!important}}
</style>''',unsafe_allow_html=True)
st.markdown('**lulugo.** &nbsp; | &nbsp; THE TRAVEL EDIT')
CAT={
'Womenswear':{'Explore':('Align Tank Top','Dance Studio Mid-Rise Pant','Cityverse Sneaker'),'Travel':('Define Jacket Nulu','Align High-Rise Pant','Cityverse Sneaker'),'Yoga':('Align Tank Top','Align High-Rise Pant'),'Run':('Swiftly Tech Short-Sleeve Shirt','Hotty Hot High-Rise Short','Blissfeel Running Shoe'),'Relax':('Scuba Oversized Half-Zip Hoodie','Groove High-Rise Flared Pant','Cityverse Sneaker')},
'Menswear':{'Explore':('Fundamental T-Shirt','ABC Classic-Fit Trouser','Cityverse Sneaker'),'Travel':('Sojourn Jacket','ABC Jogger','Cityverse Sneaker'),'Yoga':('License to Train Tank','Pace Breaker Short'),'Run':('Metal Vent Tech Short-Sleeve Shirt','Pace Breaker Short','Beyondfeel Running Shoe'),'Relax':('Steady State Hoodie','ABC Jogger','Cityverse Sneaker')}}
PALETTES={'Neutrals':'black, ivory and taupe','Coastal':'white and navy','Earth tones':'olive, brown and cream','Monochrome':'black and charcoal','Colour pop':'navy and vivid blue'}
left,right=st.columns(2,gap='large')
with left:
    asset=Path(__file__).with_name('hero.jpg')
    if asset.exists():
        st.markdown('<img class="hero" alt="Illustrative travel styling campaign" src="data:image/jpeg;base64,'+base64.b64encode(asset.read_bytes()).decode()+'">',unsafe_allow_html=True)
    st.caption('Pack less. Experience more. · Powered by Ideogram')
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
    st.session_state.pop('result',None)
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
            with st.spinner('Creating your personal travel look…'):
                result=generate(source,prompt,key)
            st.session_state.count=st.session_state.get('count',0)+1
            st.session_state.result=(result,destination,pieces)
        except RuntimeError as e: st.error(str(e))
        except (ValueError,OSError,KeyError,IndexError,requests.RequestException): st.error('Could not complete the image. Check your photo format or connection and try again.')
if 'result' in st.session_state:
    result,place,pieces=st.session_state.result
    st.subheader(f'You in {place}')
    a,b=st.columns([3,2])
    a.image(result,use_container_width=True)
    with b:
        st.markdown('**Shop the look**')
        for name in pieces:
            st.markdown(f'[{name}](https://shop.lululemon.com/search?Ntt={quote_plus(name)})')
        st.download_button('Save my look',result,'lulugo-my-look.png' if result.startswith(b'\x89PNG') else 'lulugo-my-look.webp' if result.startswith(b'RIFF') else 'lulugo-my-look.jpg','image/png' if result.startswith(b'\x89PNG') else 'image/webp' if result.startswith(b'RIFF') else 'image/jpeg')
        if st.button('Clear my look'): st.session_state.pop('result',None); st.rerun()
st.caption('Independent concept. AI styling preview, not a fit guarantee. Product families are curated; colours, availability and garment details are not verified live. Links open product searches.')
