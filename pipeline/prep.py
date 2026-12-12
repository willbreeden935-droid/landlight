import pandas as pd, numpy as np, json, math
D='/tmp/data/'
g=pd.read_parquet(D+'out_eia__yearly_generators.parquet')
cur=g[g.report_date==g.report_date.max()].copy()
cur['fips']=cur.county_id_fips.astype(str)
# existing plants >= 20 MW
ex=cur[cur.operational_status=='existing']
pl=ex.groupby('plant_id_eia').agg(name=('plant_name_eia','first'),st=('state','first'),lat=('latitude','first'),lon=('longitude','first'),fips=('fips','first'),mw=('capacity_mw','sum'),fuel=('fuel_type_code_pudl',lambda s: s.value_counts().index[0]),ba=('balancing_authority_code_eia','first'),util=('utility_name_eia','first')).reset_index()
pl=pl[(pl.mw>=20)&pl.lat.notna()]
# retiring: planned retirement date for existing fossil generators
fos={'coal','gas','oil'}
ret=ex[ex.planned_generator_retirement_date.notna() & ex.fuel_type_code_pudl.isin(fos)].copy()
ret['ry']=pd.to_datetime(ret.planned_generator_retirement_date).dt.year
rp=ret.groupby('plant_id_eia').agg(rmw=('capacity_mw','sum'),ry=('ry','min'),rfuel=('fuel_type_code_pudl',lambda s:s.value_counts().index[0])).reset_index()
# recently retired fossil (2019+)
r2=cur[(cur.operational_status=='retired')&cur.fuel_type_code_pudl.isin(fos)&cur.generator_retirement_date.notna()].copy()
r2['ry']=pd.to_datetime(r2.generator_retirement_date).dt.year
r2=r2[r2.ry>=2019]
rr=r2.groupby('plant_id_eia').agg(name=('plant_name_eia','first'),st=('state','first'),lat=('latitude','first'),lon=('longitude','first'),fips=('fips','first'),xmw=('capacity_mw','sum'),xy=('ry','max'),rfuel=('fuel_type_code_pudl',lambda s:s.value_counts().index[0]),util=('utility_name_eia','first')).reset_index()
# observed CF 2024 (latest full year with generation): use report_date 2024
y=g[(g.report_date=='2024-01-01')&(g.operational_status=='existing')&g.capacity_factor.notna()&(g.capacity_factor>0)&(g.capacity_factor<1)]
ocf={}
for fuel in ['solar','wind']:
    s=y[y.fuel_type_code_pudl==fuel]
    ocf[fuel]=s.groupby('state').apply(lambda d: float(np.average(d.capacity_factor,weights=d.capacity_mw))).round(3).to_dict()
# changelog: dropped planned (cancel/postpone proxy) + active planned
c=pd.read_parquet(D+'core_eia860m__changelog_generators.parquet')
planned={'P','L','T','U','V','TS','OT'}
c['k']=c.plant_id_eia.astype(str)+'_'+c.generator_id.astype(str)
c=c.sort_values('report_date')
ever_op=set(c[c.operational_status_code.isin({'OP','SB','OS','OA','RE'})].k)
pk=c[c.operational_status_code.isin(planned)]
first=pk.groupby('k').report_date.min(); 
ncod=pk.groupby('k').current_planned_generator_operating_date.nunique()
last=c.groupby('k').tail(1).set_index('k')
cand=[k for k in pk.k.unique() if k not in ever_op]
L=last.loc[cand].copy(); L['first']=first.loc[cand]; L['ncod']=ncod.loc[cand]
maxv=L.valid_until_date.max()
dr=L[L.valid_until_date<maxv].copy()
# possible re-filing: same plant has an operating or active-planned generator of same fuel later
opk=c[c.operational_status_code.isin({'OP','SB'})|(c.valid_until_date==maxv)]
same=set(zip(opk.plant_id_eia,opk.fuel_type_code_pudl))
dr['refiled']=[ (p,f) in same for p,f in zip(dr.plant_id_eia,dr.fuel_type_code_pudl)]
ac=L[L.valid_until_date==maxv].copy()
def tech(t):
    t=str(t)
    if 'Solar' in t: return 'solar'
    if 'Wind' in t: return 'wind'
    if 'Batter' in t: return 'storage'
    if 'Natural Gas' in t: return 'gas'
    if 'Geothermal' in t: return 'geothermal'
    if 'Hydroelectric' in t: return 'hydro'
    if any(k in t for k in ('Landfill','Wood','Municipal Solid','Waste Biomass','Biomass')): return 'bio'
    return 'other'
def agg_proj(df, extra):
    df=df.copy(); df['tech']=df.technology_description.map(tech)
    out=df.groupby(['plant_id_eia','tech']).agg(name=('plant_name_eia','first'),st=('state','first'),county=('county','first'),lat=('latitude','first'),lon=('longitude','first'),mw=('capacity_mw','sum'),dev=('utility_name_eia','first'),first=('first','min'),last=('report_date','max'),status=('operational_status_code','last'),ncod=('ncod','max'),cod=('current_planned_generator_operating_date','last'),**extra).reset_index()
    return out[out.lat.notna()]
drp=agg_proj(dr,{'refiled':('refiled','max')})
acp=agg_proj(ac,{})
# fips for projects: nearest county via plants table where possible
pfips=cur.groupby('plant_id_eia').fips.first().to_dict()
for d in (drp,acp): d['fips']=d.plant_id_eia.map(pfips)
# counties
co=pd.read_parquet(D+'out_censusdp1tract__counties.parquet',columns=['county_id_fips','county','land_area','internal_point_latitude','internal_point_longitude','dp0010001'])
co=co.rename(columns={'county_id_fips':'fips','internal_point_latitude':'lat','internal_point_longitude':'lon','dp0010001':'pop'})
co['fips']=co.fips.astype(str).str.zfill(5)
for d in (drp,acp):
    m=d.fips.isna()|(d.fips=='<NA>')|(d.fips=='None')
    if m.any():
        A=np.radians(co[['lat','lon']].astype(float).values)
        for i in d[m].index:
            la,lo=math.radians(d.at[i,'lat']),math.radians(d.at[i,'lon'])
            dd=np.sin((A[:,0]-la)/2)**2+np.cos(la)*np.cos(A[:,0])*np.sin((A[:,1]-lo)/2)**2
            d.at[i,'fips']=co.fips.iloc[int(np.argmin(dd))]
def hav(lat1,lon1,lat2,lon2):
    lat1,lon1,lat2,lon2=map(np.radians,[lat1,lon1,lat2,lon2])
    a=np.sin((lat2-lat1)/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin((lon2-lon1)/2)**2
    return 6371.0088*2*np.arcsin(np.sqrt(a))
big=pl[pl.mw>=100]
rpl=rp.merge(pl[['plant_id_eia','lat','lon']],on='plant_id_eia')
recs=[]
for r in co.itertuples():
    la,lo=float(r.lat),float(r.lon)
    d=hav(la,lo,big.lat.values,big.lon.values)
    dret=hav(la,lo,rpl.lat.values,rpl.lon.values) if len(rpl) else np.array([])
    drr=hav(la,lo,rr.lat.values.astype(float),rr.lon.values.astype(float))
    recs.append(dict(fips=r.fips,dbig=round(float(d.min()),1),mw50=round(float(big.mw.values[d<=50].sum())),ret80=round(float(rpl.rmw.values[dret<=80].sum())+float(rr.xmw.values[drr<=80].sum()))))
co=co.merge(pd.DataFrame(recs),on='fips')
co['dens']=(co['pop']/(co.land_area.astype(float))).round(1)  # land_area units checked below
dsum=drp.groupby('fips').agg(wd_n=('mw','size'),wd_mw=('mw','sum'))
asum=acp.groupby('fips').agg(pp_n=('mw','size'),pp_mw=('mw','sum'))
co=co.merge(dsum,left_on='fips',right_index=True,how='left').merge(asum,left_on='fips',right_index=True,how='left').fillna({'wd_n':0,'wd_mw':0,'pp_n':0,'pp_mw':0})
co['st']=co.fips.str[:2]
print(co.land_area.describe())
# ATB
a=pd.read_parquet(D+'core_nrelatb__yearly_projected_cost_performance.parquet')
print(a.report_year.max()); 
a=a[(a.report_year==a.report_year.max())]
print(a.technology_description.unique())
print(a.model_case_nrelatb.unique(), a.model_tax_credit_case_nrelatb.unique(), a.scenario_atb.unique())
json.dump(dict(plants=pl.round(4).to_dict('records'),retPlan=rp.round(1).to_dict('records'),retired=rr.round(4).to_dict('records'),withdrawn=drp.astype({'first':str,'last':str,'cod':str}).round(4).to_dict('records'),active=acp.astype({'first':str,'last':str,'cod':str}).round(4).to_dict('records'),counties=co.drop(columns=['land_area']).assign(area=co.land_area.astype(float).round(1)).round(4).to_dict('records'),ocf=ocf),open('/tmp/build/raw.json','w'),default=str)
a.to_pickle('/tmp/data/atb.pkl')
print(len(pl),len(rp),len(rr),len(drp),len(acp),len(co))
