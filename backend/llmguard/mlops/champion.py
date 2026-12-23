"""Atomic local champion/challenger activation and rollback."""
from __future__ import annotations
import sqlite3,uuid
from .model_lifecycle import get,transition,now
def ensure(conn):conn.execute('CREATE TABLE IF NOT EXISTS active_model(model_name TEXT PRIMARY KEY,model_id TEXT NOT NULL,updated_at TEXT NOT NULL,actor TEXT NOT NULL,reason TEXT NOT NULL)');conn.commit()
def activate(conn,model_id,actor,reason='approved activation'):
    item=get(conn,model_id)
    if not item or item['status']!='validated':raise ValueError('only validated models can become active')
    previous=conn.execute("SELECT model_id FROM active_model WHERE model_name=?",(item['model_name'],)).fetchone()
    if previous and previous[0]!=model_id:
        old=get(conn,previous[0]);
        if old and old['status']=='active':transition(conn,old['model_id'],'archived',actor,'replaced by '+model_id)
    transition(conn,model_id,'active',actor,reason);conn.execute('INSERT OR REPLACE INTO active_model VALUES(?,?,?, ?,?)',(item['model_name'],model_id,now(),actor,reason));conn.commit();return get(conn,model_id)
def champion(conn,model_name):
    row=conn.execute('SELECT model_id FROM active_model WHERE model_name=?',(model_name,)).fetchone();return get(conn,row[0]) if row else None
def rollback(conn,model_name,previous_id,actor,reason):return activate(conn,previous_id,actor,'rollback: '+reason)
