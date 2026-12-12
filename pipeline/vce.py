import fsspec, pyarrow.parquet as pq, pyarrow.compute as pc, pandas as pd, json, sys
fs=fsspec.filesystem('http')
f=fs.open('https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/out_vcerare__hourly_available_capacity_factor.parquet', block_size=8*1024*1024)
p=pq.ParquetFile(f); md=p.metadata
yrs={}
for i in range(md.num_row_groups):
    s=md.row_group(i).column(1).statistics; yrs.setdefault(s.max,[]).append(i)
print({k:len(v) for k,v in yrs.items()}, flush=True)
Y=max(yrs); rgs=yrs[Y]
acc={}
for n,i in enumerate(rgs):
    t=p.read_row_group(i, columns=['county_id_fips','capacity_factor_solar_pv','capacity_factor_onshore_wind']).to_pandas()
    g=t.groupby('county_id_fips').agg(['sum','count'])
    for fips,row in g.iterrows():
        a=acc.setdefault(fips,[0,0,0])
        a[0]+=row[('capacity_factor_solar_pv','sum')]; a[1]+=row[('capacity_factor_onshore_wind','sum')]; a[2]+=row[('capacity_factor_solar_pv','count')]
    if n%20==0: print(n,len(rgs),flush=True)
out={k:{'solar':v[0]/v[2],'wind':v[1]/v[2],'n':v[2]} for k,v in acc.items()}
json.dump({'year':int(Y),'counties':out}, open('/tmp/data/vce_county.json','w'))
print('done',len(out))
