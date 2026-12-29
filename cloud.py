import hashlib,os,secrets,json
from flask import request,jsonify,abort,Blueprint
import psycopg
from google.oauth2 import id_token
from google.auth.transport.requests import Request
cloud=Blueprint('cloud',__name__)
URL=os.getenv('DATABASE_URL')
CLIENT=os.getenv('GOOGLE_CLIENT_ID','') if URL else ''
def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

@cloud.route('/api/history',methods=['GET','POST','DELETE'])
def history():
    if not CLIENT:abort(503)
    if request.headers.get('X-Studio')!='1':abort(403)
    data=request.get_json(silent=True) or {}
    action=data.get('action') if request.method=='POST' else None
    token=request.cookies.get('rg','')
    if action=='login':
        try:
            info=id_token.verify_oauth2_token(data['credential'],Request(),CLIENT)
            if not info.get('email_verified'):abort(401)
        except (ValueError,KeyError,TypeError):abort(401)
    elif not token:abort(401)
    with psycopg.connect(URL,connect_timeout=6) as db:
        db.execute('CREATE TABLE IF NOT EXISTS rg_sessions (digest text PRIMARY KEY, owner text NOT NULL, expires timestamptz NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS rg_reports (id bigserial PRIMARY KEY, owner text NOT NULL, report jsonb NOT NULL)')
        if action=='login':
            db.execute('DELETE FROM rg_sessions WHERE expires<now() OR digest=%s',(digest(token),))
            token=secrets.token_urlsafe(32)
            db.execute("INSERT INTO rg_sessions VALUES (%s,%s,now()+interval '7 days')",(digest(token),info['sub']))
            res=jsonify(ok=True)
            res.set_cookie('rg',token,secure=True,httponly=True,samesite='Lax',max_age=604800)
            return res
        row=db.execute('SELECT owner FROM rg_sessions WHERE digest=%s AND expires>now()',(digest(token),)).fetchone()
        if not row:abort(401)
        owner=row[0]
        if action=='logout':
            db.execute('DELETE FROM rg_sessions WHERE digest=%s',(digest(token),))
            res=jsonify(ok=True)
            res.delete_cookie('rg')
            return res
        if request.method=='DELETE':
            db.execute('DELETE FROM rg_reports WHERE owner=%s',(owner,))
        elif request.method=='POST':
            report=data.get('report')
            if not isinstance(report,dict) or len(json.dumps(report))>65000:abort(400)
            db.execute('INSERT INTO rg_reports(owner,report) VALUES (%s,%s)',(owner,json.dumps(report)))
            db.execute('DELETE FROM rg_reports WHERE owner=%s AND id NOT IN (SELECT id FROM rg_reports WHERE owner=%s ORDER BY id DESC LIMIT 20)',(owner,owner))
        return jsonify([r[0] for r in db.execute('SELECT report FROM rg_reports WHERE owner=%s ORDER BY id DESC LIMIT 20',(owner,))])
