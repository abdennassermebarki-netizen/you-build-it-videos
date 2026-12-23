import os; os.environ["BUILD"]="1"; os.environ["SC"]=".34"; os.environ["SPP"]="6"
exec(open("film.py").read().replace('if __name__ == "__main__":\n    if sys','if 0:\n    if sys'))
def go(n,t):
    a=time.time(); frame(t); b=time.time(); sc.render.filepath="/tmp/p.png"; bpy.ops.render.render(); print("P",cy.debug_bvh_type,n,round(b-a,2),round(time.time()-b,2),flush=True)
go("warm",3.); go("base",3.04)
sc.render.resolution_percentage=5; go("tiny",3.08); go("tiny",3.12); sc.render.resolution_percentage=100
