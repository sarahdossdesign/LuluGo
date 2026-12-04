import streamlit as st
import requests, os, hmac, hashlib, base64
from pathlib import Path
from datetime import date, timedelta
from urllib.parse import quote_plus
from io import BytesIO
from PIL import Image

st.set_page_config(page_title='LuluGo | The Travel Edit',page_icon='🧳',layout='wide')
st.markdown("""<style>
.block-container {max-width:1180px;padding:2rem 1.5rem 2rem;}
h1,h2,h3 {letter-spacing:-.035em;}
[data-testid="stForm"] {border:0;padding:0;}
.stButton button,.stFormSubmitButton button,.stDownloadButton button {min-height:44px;border-radius:3px;font-weight:700;}
.lg-nav {display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #ddd;padding:0 0 10px;margin-bottom:12px;}
.lg-hero {position:relative;overflow:hidden;background:#e8e2d8;border-radius:3px;}
.lg-hero img {width:100%;height:clamp(240px,43vh,420px);object-fit:cover;display:block;}
.lg-copy {padding:16px 18px;background:#f5f2ed;color:#202020;}
.lg-copy h1 {font-size:clamp(27px,3vw,42px);line-height:1.04;margin:4px 0 8px;padding:0;}
.lg-copy p {margin:0;font-size:15px;}
@media(max-width:768px){.block-container{padding:1rem .9rem 2rem!important;} .lg-hero img{height:220px;} div[data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;} div[data-testid="stColumn"]{min-width:min(100%,240px)!important;} .stFormSubmitButton button{width:100%;}}
</style><div class="lg-nav"><strong style="font-size:26px;letter-spacing:-1px">lulu<span style="color:#D31334">go.</span></strong><small>THE TRAVEL EDIT · Powered by Ideogram</small></div>""",unsafe_allow_html=True)
PALETTES={'Neutral':['#E9DFCE','#A38D80','#202020'],'Coastal':['#FFFFFF','#233B59','#D4C0A0'],'Earth tones':['#E9DFCE','#788064','#624638'],'Bold':['#FFFFFF','#2454C6','#762C43'],'Monochrome':['#FFFFFF','#555555','#202020'],'Custom':['#E9DFCE','#A38D80','#202020']}
RULES={'Airport & transit':['top','pants','walk','layer'],'Sightseeing':['top','pants','walk'],'Running':['active','shorts','runshoe'],'Hiking':['active','pants','hike'],'Yoga & Pilates':['top','studio','walk'],'Gym & fitness':['active','studio','runshoe'],'Coffee & brunch':['top','pants','walk','layer'],'Beach & resort':['top','shorts','sandals','swim'],'Shopping':['top','pants','walk'],'Casual dining':['top','pants','walk','layer']}
CAT={
 'top':(['Align Tank','Swiftly Tech Short-Sleeve Shirt'],['Fundamental T-Shirt','Metal Vent Tech Short-Sleeve Shirt']),
 'pants':(['Dance Studio Mid-Rise Pant','Stretch High-Rise Jogger'],['ABC Classic-Fit Trouser','ABC Jogger']),
 'active':(['Swiftly Tech Short-Sleeve Shirt','License to Train Tank'],['Metal Vent Tech Short-Sleeve Shirt','License to Train Tank']),
 'shorts':(['Hotty Hot High-Rise Short','Speed Up High-Rise Short'],['Pace Breaker Short','License to Train Short']),
 'studio':(['Align High-Rise Pant','Wunder Train High-Rise Tight'],['License to Train Short','Pace Breaker Short']),
 'layer':(['Define Jacket','Scuba Oversized Half-Zip Hoodie'],['Sojourn Jacket','Steady State Hoodie']),
 'warm':(['Scuba Oversized Half-Zip Hoodie','Scuba Full-Zip Hoodie'],['Steady State Hoodie','Steady State Crew']),
 'coat':(['Wunder Puff Jacket'],['Wunder Puff Jacket']),
 'rain':(['Rain Rebel Jacket'],['Waterproof Rain Jacket'])}
OWN={'walk':'Walking sneakers','runshoe':'Running shoes','hike':'Hiking shoes','sandals':'Sandals','swim':'Swimwear'}
WEIGHT={'top':.18,'pants':.45,'active':.18,'shorts':.2,'studio':.25,'layer':.55,'warm':.6,'coat':.9,'rain':.25,'walk':.65,'runshoe':.6,'hike':.9,'sandals':.35,'swim':.15}
hero, planner=st.columns([1,1],gap='large')
with hero:
    asset=Path(__file__).parent/'hero.jpg'
    encoded=base64.b64encode(asset.read_bytes()).decode() if asset.exists() else ''
    image_tag=f'<img src="data:image/jpeg;base64,{encoded}" alt="AI travel wardrobe styling preview">' if encoded else ''
    st.markdown('<div class="lg-hero">'+image_tag+'<div class="lg-copy"><small>PACK LESS. EXPERIENCE MORE.</small><h1>Wherever you go,<br>move your way.</h1><p>Curate your travel wardrobe. See yourself there.</p></div></div>',unsafe_allow_html=True)
with planner:
    st.subheader('Create your travel edit')
    with st.form('trip_form'):
        destination=st.text_input('Destination','Lisbon',max_chars=120)
        a,b=st.columns(2)
        days=a.number_input('Days',1,30,7)
        presentation=b.selectbox('Shop',['Womenswear','Menswear','Unisex'])
        activities=st.multiselect('Activities',list(RULES),default=['Sightseeing','Coffee & brunch','Airport & transit'])
        a,b=st.columns(2)
        palette_choice=a.selectbox('Colour palette',list(PALETTES))
        bag=b.selectbox('Baggage',['Carry-on','Personal item','Checked luggage'])
        with st.expander('More trip preferences'):
            start=st.date_input('Departure',date.today()+timedelta(days=7))
            climate=st.selectbox('Expected climate',['Warm','Cool / rainy','Cold'])
            style=st.selectbox('Fashion aesthetic',['Minimalist','Quiet luxury','Classic','Streetwear','Bohemian','Sporty'])
            laundry=st.checkbox('Laundry available every four days')
        submitted=st.form_submit_button('Create my travel edit',type='primary',use_container_width=True)
with planner:
    with st.expander('See yourself there — add your photo', expanded=False):
        photo=st.file_uploader('Your full-body photo (optional)',type=['jpg','jpeg','png','webp'],key='personal_photo')
        consent=st.checkbox('I am an adult, this is my own photo, and I consent to sending it to Ideogram. Source images may be saved to the API account.',key='personal_consent')
        st.caption('Use a clothed, well-lit photo. AI styling is not a fit prediction.')
st.caption('Independent concept · Suggested products and colours are not live inventory. AI styling previews.')
if submitted:
    if not destination.strip() or not activities: st.error('Enter a destination and select activities.')
    else:
        st.session_state.trip=(destination,start,days,climate,activities,presentation,style,bag,laundry)
        st.session_state.trip_id=st.session_state.get('trip_id',0)+1
        st.session_state.gallery={}
        st.session_state.initial_palette=palette_choice
if 'trip' not in st.session_state: st.stop()
destination,start,days,climate,activities,presentation,style,bag,laundry=st.session_state.trip
prefix=str(st.session_state.trip_id)
st.header(f'Your {destination} travel edit')
st.caption(f'{days} days · {start} · {style} · {bag}')
with st.expander('Colour story'):
    palette=st.selectbox('Colour palette',list(PALETTES),index=list(PALETTES).index(st.session_state.get('initial_palette','Neutral')),key=prefix+'palette')
    colors=PALETTES[palette].copy()
    cols=st.columns(3)
    for i,col in enumerate(cols):
        with col:
            if palette=='Custom': colors[i]=st.color_picker(f'Colour {i+1}',colors[i],key=prefix+f'custom{i}')
            st.markdown(f'<div style="background:{colors[i]};height:42px;border:1px solid #ccc;border-radius:8px"></div>',unsafe_allow_html=True)
            st.caption(colors[i])
outfits={}
for act in activities:
    keys=RULES[act].copy()
    if climate=='Cold': keys=[{'shorts':'pants','sandals':'walk'}.get(k,k) for k in keys]+['warm','coat']
    elif climate=='Cool / rainy': keys+=['rain']
    outfits[act]=list(dict.fromkeys(keys))
used=list(dict.fromkeys(k for keys in outfits.values() for k in keys))
with st.expander('Curate your wardrobe'):
    st.caption('Keep, swap or remove pieces. Choose a suggested colour for each. Links open product searches, not verified SKU pages.')
    selected={}; refs={}
    for k in used:
        choices=([OWN[k]] if k in OWN else list(dict.fromkeys(CAT[k][0]+CAT[k][1])) if presentation=='Unisex' else CAT[k][int(presentation=='Menswear')])
        with st.container(border=True):
            a,b,c=st.columns([1,3,2])
            keep=a.checkbox('Pack',True,key=prefix+k+'keep')
            name=b.selectbox('Product',choices,key=prefix+k+'name')
            color=c.selectbox('Colour',colors,index=0 if k in ['top','active'] else 1 if k in ['pants','shorts','warm'] else 2,key=prefix+k+'color'+palette+repr(colors))
            if k not in OWN: st.markdown('[Explore product at lululemon](https://shop.lululemon.com/search?Ntt='+quote_plus(name)+')')
            else: st.caption('From your own wardrobe')
            if keep:
                selected[k]=f'{name} in colour {color}'
                with st.expander('Optional actual product reference photo'):
                    upload=st.file_uploader('Upload an authorized product photo',type=['jpg','jpeg','png','webp'],key=prefix+k+'ref'+name+color)
                    if upload: refs[k]=upload
approved={}
st.subheader('03 / Looks for every move')
for act,keys in outfits.items():
    missing=[k for k in keys if k not in selected]
    if missing: st.warning(f'{act}: add back {", ".join(missing)} to complete this look.')
    else:
        approved[act]=keys
        st.markdown('**'+act+'** — '+', '.join(selected[k] for k in keys))
interval=min(days,4) if laundry else days
packing=[(name,1+((interval-1)//2 if k=='top' else 0),WEIGHT[k]) for k,name in selected.items()]+[('Underwear',interval,.06),('Socks',interval,.05),('Sleepwear',1,.25),('Toiletries',1,.8)]
weight=sum(q*w for _,q,w in packing)
a,b,c=st.columns(3); a.metric('Complete looks',len(approved)); b.metric('Selected pieces',len(selected)); c.metric('Estimated contents',f'{weight:.1f} kg')
if weight>{'Personal item':4,'Carry-on':7,'Checked luggage':20}[bag]: st.warning('Above illustrative packing target. Consider laundry or larger baggage.')
st.caption('Weights are estimates, not airline allowances or guarantees of fit.')
st.subheader('04 / Picture yourself there')
modes=['Premium flat lay','Studio model','Destination editorial','Try it on me — studio','Try it on me — destination']
mode=st.radio('Visualization',modes,index=4 if photo else 2,key=prefix+'mode'+str(bool(photo)))
personal=mode.startswith('Try it')
if personal and not photo: st.info('Open See yourself there beside the trip planner to upload your photo.')
if not personal: photo=None
scene=st.text_input('Specific setting (optional)',placeholder='e.g. a sunny street in Lisbon',max_chars=160) if 'destination' in mode.lower() else ''
looks=st.multiselect('Outfits to generate',list(approved),default=list(approved)[:2],key=prefix+'looks'+repr(list(approved)))
access=str(st.secrets.get('DEMO_PASSWORD',os.getenv('DEMO_PASSWORD','')))
api_key=str(st.secrets.get('IDEOGRAM_API_KEY',os.getenv('IDEOGRAM_API_KEY','')))
entered=st.text_input('Demo access code',type='password')
remaining=max(0,5-st.session_state.get('image_count',0))
st.caption(f'{len(looks)} paid requests selected · {remaining} requests left in this session. Reference workflows may have different prices.')
def image_bytes(upload):
    if upload.size>10*1024*1024: raise ValueError('Image too large')
    with Image.open(BytesIO(upload.getvalue())) as im:
        im.thumbnail((1600,1600)); out=BytesIO(); im.convert('RGB').save(out,format='JPEG',quality=92); return out.getvalue()
def fingerprint(upload): return hashlib.sha256(upload.getvalue()).hexdigest() if upload else ''
signature=repr((prefix,selected,mode,scene,fingerprint(photo),[(k,fingerprint(v)) for k,v in refs.items()]))
if st.session_state.get('signature')!=signature or (personal and not consent):
    st.session_state.gallery={}; st.session_state.signature=signature
if st.button('Generate my travel lookbook',type='primary'):
    if not access or not hmac.compare_digest(entered.encode(),access.encode()): st.error('Enter the correct demo access code.')
    elif not api_key: st.error('API key missing.')
    elif personal and (not photo or not consent): st.error('Upload your photo and confirm consent.')
    elif not looks or len(looks)>remaining: st.error('Choose outfits within your remaining request limit.')
    else:
        for act in looks:
            keys=approved[act]
            direction='Precisely arranged overhead flat lay, ivory background' if mode=='Premium flat lay' else 'Full-body editorial photograph in a seamless neutral studio' if 'studio' in mode.lower() else f'Full-body travel editorial in {scene or destination}'
            prompt=f'{direction}. Activity: {act}. Destination: {destination}. Climate: {climate}. Fashion aesthetic: {style}. Fashion category: {presentation}. Clothing and accessories: '+', '.join(selected[k] for k in keys)+'. Premium athletic fashion photography, natural light, realistic fabric texture and stitching, accurate colour, no invented text or logos, no additional garments.'
            if personal: prompt+=' Use the person in the source photo, preserve their facial features, skin tone and body proportions; replace clothing with the specified outfit and change the setting as requested.'
            try:
                with st.spinner('Creating '+act+'…'):
                    product_refs=[(k,image_bytes(refs[k])) for k in keys if k in refs]
                    if personal or product_refs:
                        source=image_bytes(photo) if personal else product_refs.pop(0)[1]
                        if product_refs: prompt+=' Match the garment reference photographs closely, preserving construction and colour where consistent with the selected palette.'
                        files=[('image',('source.jpg',source,'image/jpeg'))]+[('reference_images',(k+'.jpg',v,'image/jpeg')) for k,v in product_refs[:4]]
                        st.session_state.image_count=st.session_state.get('image_count',0)+1
                        r=requests.post('https://api.ideogram.ai/v2/image/remix/ideogram-4-5',headers={'Api-Key':api_key},data={'prompt':prompt,'quality':'high'},files=files,timeout=180)
                    else:
                        st.session_state.image_count=st.session_state.get('image_count',0)+1
                        r=requests.post('https://api.ideogram.ai/v1/ideogram-v3/generate',headers={'Api-Key':api_key},json={'prompt':prompt,'rendering_speed':'QUALITY','aspect_ratio':'4x5','magic_prompt':'OFF','style_type':'REALISTIC'},timeout=180)
                    if r.status_code!=200: st.error(f'{act}: Ideogram HTTP {r.status_code}. Check credits, access and request settings.'); continue
                    result=r.json()['data'][0]
                    if result.get('is_image_safe') is False: st.warning('Image unavailable after safety review.'); continue
                    img=requests.get(result['url'],timeout=40); img.raise_for_status()
                    with Image.open(BytesIO(img.content)) as im:
                        out=BytesIO(); im.save(out,format='PNG')
                    st.session_state.gallery[act]=out.getvalue()
            except (requests.RequestException,KeyError,IndexError,ValueError,OSError): st.error(f'Unable to create {act}. Check image format or try again.')
if st.session_state.get('gallery'):
    st.subheader('Your travel lookbook')
    cols=st.columns(2)
    for i,(act,img) in enumerate(st.session_state.gallery.items()):
        with cols[i%2]:
            st.image(img,caption=act,use_container_width=True)
            st.download_button('Download look',img,f'lulugo-{i+1}.png',mime='image/png',key=f'dl{i}')
    if st.button('Clear generated images'): st.session_state.gallery={}; st.rerun()
st.caption('AI previews may change garment details and personal appearance. Product references are optional; only upload images you have permission to use.')
with st.expander('Packing checklist'):
    for i,(name,q,w) in enumerate(packing): st.checkbox(f'{q} × {name}',key=prefix+f'pack{i}'+name)
    st.download_button('Download packing list','\n'.join([f'LuluGo — {destination}']+[f'{q} x {n}' for n,q,w in packing]+['','Outfits:']+[act+': '+', '.join(selected[k] for k in keys) for act,keys in approved.items()]),'lulugo-packing.txt')

st.divider()
st.caption('LuluGo · Independent travel styling concept · Powered by Ideogram. No official brand affiliation.')
