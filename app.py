import streamlit as st
import requests, os, hmac
from datetime import date, timedelta
st.set_page_config(page_title='LuluGo', page_icon='🧳', layout='wide')
st.markdown("<style>.stApp {background:#faf9f6;color:#171717} div[data-testid='stMetric'] {border:1px solid #dedbd5;padding:12px;border-radius:12px} </style>",unsafe_allow_html=True)
st.title('LuluGo')
st.caption('PACK FOR EVERY MOVE.  •  Powered by Ideogram')
st.write('A lululemon-inspired travel capsule wardrobe, built around your activities.')
st.caption('Independent concept prototype; not affiliated with lululemon. Product families are illustrative, not live inventory.')
PALETTES={'Neutral':['cream','taupe','black'],'Coastal':['white','navy','sand'],'Earth tones':['cream','olive','brown'],'Bold':['white','cobalt blue','burgundy'],'Monochrome':['white','charcoal','black'],'Surprise me':['ivory','olive','navy']}
RULES={'Airport & transit':('base','casual','walk','jacket'),'Sightseeing':('base','casual','walk'),'Running':('active','shorts','runshoe'),'Hiking':('active','trail','hike'),'Yoga & Pilates':('base','studio','walk'),'Gym & fitness':('active','studio','runshoe'),'Coffee & brunch':('base','casual','walk','jacket'),'Beach & resort':('base','shorts','sandals','swim'),'Shopping':('base','casual','walk'),'Casual dining':('base','casual','walk','jacket')}
WEIGHTS={'base':.18,'dressy':.22,'casual':.45,'tailored':.4,'walk':.65,'smart':.55,'shorts':.2,'sandals':.35,'swim':.15,'active':.18,'trail':.35,'hike':.9,'jacket':.55,'covered':.25,'formal':.35,'formalbottom':.45,'warm':.6,'coat':.9,'rain':.25}
WEIGHTS.update({'studio':.25,'runshoe':.6})
def plan(activities, palette, climate, style, days, laundry, bag, presentation):
    a,b,c=palette
    women=presentation=='Womenswear'
    men=presentation=='Menswear'
    items={'base':f'{a} '+('Align tank' if women else 'Fundamental T-shirt' if men else 'everyday performance T-shirt'), 'casual':f'{b} '+('Dance Studio pants' if women else 'ABC trousers' if men else 'stretch travel trousers'), 'walk':f'{c} walking sneakers (own wardrobe)', 'active':f'{a} '+('Swiftly Tech top' if women else 'Metal Vent Tech top' if men else 'sweat-wicking training top'), 'shorts':f'{b} '+('Hotty Hot shorts' if women else 'Pace Breaker shorts' if men else 'running shorts'), 'trail':f'{b} technical hiking trousers', 'hike':f'{c} hiking shoes (own wardrobe)', 'studio':f'{c} '+('Align leggings' if women else 'License to Train shorts' if men else 'stretch studio bottoms'), 'runshoe':f'{c} running shoes (own wardrobe)', 'jacket':f'{c} '+('Define Jacket' if women else 'Sojourn jacket' if men else 'lightweight stretch jacket'), 'sandals':f'{c} sandals (own wardrobe)', 'swim':f'{c} swimwear (own wardrobe)', 'warm':f'{b} fleece midlayer','coat':f'{c} insulated coat','rain':f'{c} waterproof shell'}
    outfits={}
    for act in activities:
        keys=list(RULES[act])
        if climate=='Cold':
            keys=[{'shorts':'casual','sandals':'walk'}.get(k,k) for k in keys]+['warm','coat']
        elif climate=='Cool / rainy': keys+=['rain']
        outfits[act]=list(dict.fromkeys(keys))
    used=list(dict.fromkeys(k for keys in outfits.values() for k in keys))
    # Share compatible trousers and shoes where activity rules permit.
    if 'casual' in used and 'tailored' in used:
        for act in outfits: outfits[act]=list(dict.fromkeys('tailored' if k=='casual' else k for k in outfits[act]))
    used=list(dict.fromkeys(k for keys in outfits.values() for k in keys))
    interval=min(days,4) if laundry else days
    extra=max(0,(interval-1)//2)
    packing=[(items[k],1+(extra if k=='base' else 0),WEIGHTS[k]) for k in used]
    packing += [('Underwear',interval,.06),('Socks',interval,.05),('Sleepwear',1,.25),('Toiletries and essentials allowance',1,.8)]
    weight=sum(q*w for _,q,w in packing)
    return items,outfits,packing,weight
with st.form('trip_form'):
    x,y=st.columns(2)
    with x:
        destination=st.text_input('Destination','Lisbon')
        start=st.date_input('Departure',date.today()+timedelta(days=7))
        days=st.slider('Trip length (days)',1,30,7)
        climate=st.selectbox('Expected climate (choose for your dates)',['Warm','Cool / rainy','Cold'])
        activities=st.multiselect('Activities',list(RULES),default=['Sightseeing','Coffee & brunch','Airport & transit'])
    with y:
        presentation=st.selectbox('Fashion category',['Womenswear','Menswear','Unisex'])
        style=st.selectbox('Fashion aesthetic',['Minimalist','Quiet luxury','Classic','Streetwear','Bohemian','Sporty'])
        palette=st.selectbox('Colour palette',list(PALETTES))
        bag=st.selectbox('Baggage',['Personal item','Carry-on','Checked luggage'])
        laundry=st.checkbox('Laundry available every four days')
    submitted=st.form_submit_button('Build my travel wardrobe',type='primary')
if submitted:
    if not destination.strip() or not activities: st.error('Enter a destination and select at least one activity.')
    else:
        st.session_state['trip']=(destination,start,days,climate,activities,presentation,style,palette,bag,laundry)
        st.session_state.pop('visual',None)
if 'trip' in st.session_state:
    destination,start,days,climate,activities,presentation,style,palette,bag,laundry=st.session_state.trip
    items,outfits,packing,weight=plan(activities,PALETTES[palette],climate,style,days,laundry,bag,presentation)
    st.header(f'Your {destination} travel edit')
    st.caption(f'{start} · {days} days · {style} · {presentation} · {bag}')
    a,b,c=st.columns(3); a.metric('Activity looks',len(outfits)); b.metric('Unique outfit pieces',len(set(k for v in outfits.values() for k in v))); c.metric('Estimated contents',f'{weight:.1f} kg')
    limit={'Personal item':4,'Carry-on':7,'Checked luggage':20}[bag]
    if weight>limit: st.warning('Above the illustrative packing target. Consider laundry, wearing bulky pieces in transit, or larger luggage.')
    st.caption('Weight is a rough estimate excluding the bag itself. Targets are not airline allowances or guarantees of physical fit. Climate is user-selected; check forecasts and venue dress codes.')
    st.subheader('Activity outfits')
    for act,keys in outfits.items(): st.markdown('**'+act+'** — '+', '.join(items[k] for k in keys))
    st.caption('Reuse the same named pieces across activities; wash sweaty garments before reuse.')
    st.subheader('Packing checklist')
    for i,(name,q,w) in enumerate(packing): st.checkbox(f'{q} × {name}',key=f'pack_{i}_{name}_{q}')
    st.download_button('Download packing list', '\n'.join([f'LuluGo — {destination}']+[f'{q} x {n}' for n,q,w in packing]+['','Outfits:']+[act+': '+', '.join(items[k] for k in keys) for act,keys in outfits.items()]),'lulugo-packing.txt')
    st.subheader('Ideogram lookbook')
    act=st.selectbox('Choose an activity to visualize',list(outfits))
    st.caption('One paid API image per click. AI visualizations, not verified lululemon product photographs. Colours and availability are illustrative.')
    access=str(st.secrets.get('DEMO_PASSWORD',os.getenv('DEMO_PASSWORD','')))
    api_key=str(st.secrets.get('IDEOGRAM_API_KEY',os.getenv('IDEOGRAM_API_KEY','')))
    entered=st.text_input('Demo access code',type='password') if access else ''
    if st.button('Generate outfit image',type='primary'):
        if not access:
            st.error('Demo password missing from Streamlit Secrets.')
        elif not hmac.compare_digest(entered.encode(),access.encode()):
            st.error('Incorrect demo password. Please try again.')
        elif not api_key:
            st.error('Configure IDEOGRAM_API_KEY in app secrets.')
        elif st.session_state.get('image_count',0)>=5:
            st.warning('Five image limit reached for this session.')
        else:
            prompt=f'Premium athletic travel editorial fashion flat lay, lululemon-inspired, {presentation}, {style} aesthetic, for {act} in {destination}, {climate} climate. Show exactly these garments: '+', '.join(items[k] for k in outfits[act])+'. Clean light background, realistic fabrics, no text, no additional garments.'
            try:
                with st.spinner('Creating your outfit…'):
                    st.session_state.image_count=st.session_state.get('image_count',0)+1
                    r=requests.post(
                        'https://api.ideogram.ai/v1/ideogram-v3/generate',
                        headers={'Api-Key':api_key},
                        json={
                            'prompt':prompt,
                            'rendering_speed':'QUALITY',
                            'aspect_ratio':'4x5',
                            'magic_prompt':'OFF'
                            'style_type':'REALISTIC',
                        },
                        timeout=100
                    )
                    if r.status_code!=200:
                        st.error(f'Ideogram returned HTTP {r.status_code}. Check API credits, key and availability.')
                    else:
                        url=r.json()['data'][0]['url']
                        img=requests.get(url,timeout=30)
                        img.raise_for_status()
                        st.session_state.visual=(act,img.content)
            except (requests.RequestException,KeyError,IndexError,ValueError):
                st.error('Image generation or download failed. Please try again later.')
    if 'visual' in st.session_state:
        label,img=st.session_state.visual
        st.image(img,caption=label,width=420)
        st.download_button('Download outfit image',img,'lulugo-outfit.png')
