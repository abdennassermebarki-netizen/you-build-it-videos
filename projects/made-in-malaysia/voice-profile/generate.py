import json,urllib.request,sys,time
P=json.load(open("prof.json"));pid=P.get("id") or P["profile_id"]
L=["How many of these thirty-five Malaysian brands do you know? The last one might surprise you!",
"Petronas. Proton. Pero-doo-ah. Modenas. Air Asia. Malaysia Airlines. Maybank. C I M B. Genting. Maxis. Astro.",
"Mah-mee. Julie's. Ramly Burger. Boh Tea. Spritzer. Farm Fresh. Adabi. Old Town White Coffee. Zus Coffee. Tea Live. Secret Recipe. Marrybrown.",
"Padini. Vinchee. Bonia. Parkson. Mister D I Y. My-deen. Pensonic. Khind. Royal Selangor. Top Glove. Car-some.",
"And number thirty-five? Grab! It's based in Singapore now, but it was born in Kuala Lumpur. How many did you get? Comment your score, and tell me which country is next!"]
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for i in map(int,sys.argv[2:]):
    t=time.time();b=json.dumps(dict(model="voxcpm2",voice=pid,input=L[i],language="en",response_format="wav",seed=int(sys.argv[1]))).encode()
    try:
        r=op.open(urllib.request.Request("http://localhost:3900/v1/audio/speech",data=b,headers={"Content-Type":"application/json"}),timeout=900).read();open(f"p{i}_{sys.argv[1]}.wav","wb").write(r);print(i,len(r),round(time.time()-t),"s",flush=True)
    except urllib.error.HTTPError as e:print(i,e.code,e.read()[:400],flush=True)
