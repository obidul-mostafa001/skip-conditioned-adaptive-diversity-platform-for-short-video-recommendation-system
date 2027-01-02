"""Local HTTP benchmark, disposable database only."""
import httpx, time, statistics, json
from concurrent.futures import ThreadPoolExecutor
def work(i):
    with httpx.Client(base_url='http://127.0.0.1:8183',timeout=45,trust_env=False) as c:
        results=[]
        for j in range(6):
            start=time.perf_counter()
            r=c.get('/api/videos',params={'limit':25,'offset':25*(i+j)%950})
            r.raise_for_status()
            item=r.json()[0]
            mid=time.perf_counter()
            r=c.get('/media/'+item['video_url'].split('/')[-1],headers={'Range':'bytes=0-4095'})
            assert r.status_code==206 and len(r.content)==4096
            results.append(((mid-start)*1000,(time.perf_counter()-mid)*1000))
        return results
if __name__=='__main__':
    with ThreadPoolExecutor(12) as pool:
        rows=sum(pool.map(work,range(12)),[])
    out={'concurrency':12,'requests':2*len(rows),'scope':'Local HTTP, 25-item pages and first 4096 bytes'}
    for name,x in zip(['catalog','range'],zip(*rows)):
        out[name]=dict(median_ms=round(statistics.median(x),1),p95_ms=round(sorted(x)[68],1))
    print(json.dumps(out))
