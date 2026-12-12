import pandas as pd, numpy as np, json
R=json.load(open('/tmp/build/raw.json'))
V=json.load(open('/tmp/data/vce_county.json'))
def hav(lat1,lon1,lat2,lon2):
    lat1,lon1,lat2,lon2=map(np.radians,[lat1,lon1,lat2,lon2])
    a=np.sin((lat2-lat1)/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin((lon2-lon1)/2)**2
    return 6371.0088*2*np.arcsin(np.sqrt(a))
co=pd.DataFrame(R['counties'])
co['akm']=co.area/1e6
co['dens']=(co['pop']/co.akm).round(1)
co['sol']=co.fips.map(lambda f: V['counties'].get(f,{}).get('solar'))
co['win']=co.fips.map(lambda f: V['counties'].get(f,{}).get('wind'))
print('missing vce',co.sol.isna().sum())
pl=pd.DataFrame(R['plants']); rr=pd.DataFrame(R['retired']); rp=pd.DataFrame(R['retPlan'])
wd=pd.DataFrame(R['withdrawn']); ac=pd.DataFrame(R['active'])
# withdrawn context
g=pd.read_parquet('/tmp/data/out_eia__yearly_generators.parquet')
cur=g[(g.report_date==g.report_date.max())&(g.operational_status=='existing')&g.latitude.notna()].copy()
cur['od']=pd.to_datetime(cur.generator_operating_date)
def tech(f,t):
    t=str(t)
    if 'Batter' in t: return 'storage'
    if 'Geothermal' in t: return 'geothermal'
    if 'Hydroelectric' in t: return 'hydro'
    if any(k in t for k in ('Landfill','Wood','Municipal Solid','Waste Biomass','Biomass')): return 'bio'
    return f
cur['tech']=[tech(f,t) for f,t in zip(cur.fuel_type_code_pudl,cur.technology_description)]
# new-technology proxies per county
pt=cur.groupby(['plant_id_eia','tech']).agg(name=('plant_name_eia','first'),st=('state','first'),lat=('latitude','first'),lon=('longitude','first'),mw=('capacity_mw','sum')).reset_index()
GEO=pt[pt.tech=='geothermal'];BIO=pt[pt.tech=='bio'];HYD=pt[(pt.tech=='hydro')]
xs=[]
for r in co.itertuples():
    dg=hav(r.lat,r.lon,GEO.lat.values,GEO.lon.values);db=hav(r.lat,r.lon,BIO.lat.values,BIO.lon.values);dh=hav(r.lat,r.lon,HYD.lat.values,HYD.lon.values)
    xs.append(dict(fips=r.fips,geo_d=round(float(dg.min()),1),geo_mw=round(float(GEO.mw.values[dg<=100].sum())),bio_mw=round(float(BIO.mw.values[db<=80].sum()),1),bio_n=int((db<=80).sum()),hyd_mw=round(float(HYD.mw.values[dh<=50].sum())),hyd_n=int((dh<=25).sum())))
co=co.merge(pd.DataFrame(xs),on='fips')
PT=pt[pt.tech.isin(['geothermal','bio','hydro'])&(pt.mw>=1)]
rpl=rp.merge(pl[['plant_id_eia','lat','lon','name']],on='plant_id_eia')
nbb=[];nbr=[];nba=[]
for r in wd.itertuples():
    last=pd.Timestamp(r.last)
    s=cur[(cur.tech==r.tech)&(cur.od>last)]
    d=hav(r.lat,r.lon,s.latitude.values,s.longitude.values)
    nbb.append(round(float(s.capacity_mw.values[d<=50].sum()),1))
    d2=hav(r.lat,r.lon,rpl.lat.values,rpl.lon.values); d3=hav(r.lat,r.lon,rr.lat.values,rr.lon.values)
    nbr.append(round(float(rpl.rmw.values[d2<=80].sum()+rr.xmw.values[d3<=80].sum()),1))
    d4=hav(r.lat,r.lon,ac.lat.values,ac.lon.values)
    nba.append(round(float(ac.mw.values[d4<=50].sum()),1))
wd['nb_built']=nbb; wd['nb_ret']=nbr; wd['nb_active']=nba
# changes feed (last 12 months of EIA-860M)
c=pd.read_parquet('/tmp/data/core_eia860m__changelog_generators.parquet').sort_values('report_date')
c['k']=c.plant_id_eia.astype(str)+'_'+c.generator_id.astype(str)
mx=c.report_date.max(); cut=(pd.Timestamp(mx)-pd.DateOffset(months=12)).date()
planned={'P','L','T','U','V','TS','OT'}
ev=[]
fst=c.groupby('k').head(1); 
for r in fst[(fst.report_date>cut)&fst.operational_status_code.isin(planned)].itertuples():
    ev.append(dict(d=str(r.report_date),t='new',n=r.plant_name_eia,st=r.state,co=r.county,mw=r.capacity_mw,tech=r.technology_description,lat=r.latitude,lon=r.longitude,p=int(r.plant_id_eia)))
lst=c.groupby('k').tail(1)
for r in lst[(lst.valid_until_date>cut)&(lst.valid_until_date<=mx)&lst.operational_status_code.isin(planned)].itertuples():
    ev.append(dict(d=str(r.valid_until_date),t='dropped',n=r.plant_name_eia,st=r.state,co=r.county,mw=r.capacity_mw,tech=r.technology_description,lat=r.latitude,lon=r.longitude,p=int(r.plant_id_eia)))
c['prt']=c.groupby('k').planned_generator_retirement_date.shift()
m=(c.report_date>cut)&c.planned_generator_retirement_date.notna()&(c.planned_generator_retirement_date.astype(str)!=c.prt.astype(str))&c.fuel_type_code_pudl.isin(['coal','gas','oil'])
for r in c[m].itertuples():
    ev.append(dict(d=str(r.report_date),t='retire',n=r.plant_name_eia,st=r.state,co=r.county,mw=r.capacity_mw,tech=r.technology_description,lat=r.latitude,lon=r.longitude,p=int(r.plant_id_eia),x=str(r.planned_generator_retirement_date)))
c['pcod']=c.groupby('k').current_planned_generator_operating_date.shift()
m=(c.report_date>cut)&c.operational_status_code.isin(planned)&c.pcod.notna()&c.current_planned_generator_operating_date.notna()
m=m&(pd.to_datetime(c.current_planned_generator_operating_date,errors='coerce')>pd.to_datetime(c.pcod,errors='coerce')+pd.DateOffset(months=5))
for r in c[m].itertuples():
    ev.append(dict(d=str(r.report_date),t='delay',n=r.plant_name_eia,st=r.state,co=r.county,mw=r.capacity_mw,tech=r.technology_description,lat=r.latitude,lon=r.longitude,p=int(r.plant_id_eia),x=str(r.pcod)+' → '+str(r.current_planned_generator_operating_date)))
E=pd.DataFrame(ev); E=E[E.lat.notna()]
# aggregate events per plant/type/date to reduce
E=E.groupby(['d','t','p']).agg(n=('n','first'),st=('st','first'),co=('co','first'),mw=('mw','sum'),tech=('tech','first'),lat=('lat','first'),lon=('lon','first'),x=('x','first') if 'x' in E else ('n','first')).reset_index().sort_values('d',ascending=False)
print(E.t.value_counts())
# ATB defaults
a=pd.read_pickle('/tmp/data/atb.pkl')
def atb(t,d2=None):
    s=a[(a.technology_description==t)&(a.scenario_atb=='Moderate')&(a.projection_year==2026)&(a.model_case_nrelatb=='Market' if (a.model_case_nrelatb=='Market').any() else True)]
    s=s[s.model_case_nrelatb=='R&D'] if (s.model_case_nrelatb=='R&D').any() else s
    if d2: s=s[s.technology_description_detail_2==d2]
    s=s[s.cost_recovery_period_years==30]
    return dict(capex=round(float(s.capex_per_kw.median())),grid=round(float(s.capex_grid_connection_per_kw.median())),fom=round(float(s.opex_fixed_per_kw.median()),1))
ATB={'solar':atb('UtilityPV'),'wind':atb('LandbasedWind'),'storage':atb('Utility-Scale Battery Storage','Lithium Ion - 4 Hr'),'geothermal':atb('Geothermal','Hydro / Binary'),'bio':atb('Biopower'),'hydro':atb('Hydropower','NPD 2')}
for k,t,d2 in [('geothermal','Geothermal','Hydro / Binary'),('bio','Biopower',None),('hydro','Hydropower','NPD 2')]:
    s2=a[(a.technology_description==t)&(a.scenario_atb=='Moderate')&(a.projection_year==2026)&(a.model_case_nrelatb=='R&D')&(a.cost_recovery_period_years==30)]
    if d2: s2=s2[s2.technology_description_detail_2==d2]
    ATB[k]['cf']=round(float(s2.capacity_factor.median())*100,1); ATB[k]['vom']=round(float(s2.opex_variable_per_mwh.fillna(0).median()+s2.fuel_cost_per_mwh.fillna(0).median()),1)
print(ATB)
cols=['fips','county','st','lat','lon','pop','dens','akm','sol','win','dbig','mw50','ret80','wd_n','wd_mw','pp_n','pp_mw','geo_d','geo_mw','bio_mw','bio_n','hyd_mw','hyd_n']
co=co[co.st.astype(int)<=56]
out=dict(
 meta=dict(eia_gen=str(g.report_date.max())[:10], eia860m=str(mx), vce_year=V['year'], built='2026-12-12'),
 C=[[r[k] if not (isinstance(r[k],float) and np.isnan(r[k])) else None for k in cols] for r in co[cols].round(4).to_dict('records')], Ccols=cols,
 P=pl[['plant_id_eia','name','st','lat','lon','mw','fuel','util']].round(4).values.tolist(),
 RP=rpl[['plant_id_eia','name','lat','lon','rmw','ry','rfuel']].round(4).values.tolist(),
 RR=rr[['plant_id_eia','name','st','lat','lon','xmw','xy','rfuel','util']].round(4).values.tolist(),
 W=wd[['plant_id_eia','tech','name','st','county','lat','lon','mw','dev','first','last','status','ncod','cod','refiled','fips','nb_built','nb_ret','nb_active']].round(4).values.tolist(),
 A=ac[['plant_id_eia','tech','name','st','county','lat','lon','mw','dev','status','cod','fips']].round(4).values.tolist(),
 E=E[['d','t','n','st','co','mw','tech','lat','lon','x']].round(4).values.tolist(),
 PT=PT[['tech','name','st','lat','lon','mw']].round(3).values.tolist(),
 ocf=R['ocf'], atb=ATB)
s=json.dumps(out,default=lambda o: None if o is None else str(o),separators=(',',':')).replace('NaN','null')
open('/tmp/build/data.json','w').write(s); print(len(s))
