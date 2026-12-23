"""Controlled local MCP-compatible registry and mediation simulation."""
from __future__ import annotations
import hashlib,json,sqlite3
from datetime import datetime,timezone
from .tool_firewall import ToolFirewall
def now():return datetime.now(timezone.utc).isoformat()
def fingerprint(value):return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
class MCPGateway:
    def __init__(self,conn):self.conn=conn;ToolFirewall(conn).ensure();conn.execute('CREATE TABLE IF NOT EXISTS mcp_servers(server_id TEXT PRIMARY KEY,organization_id TEXT NOT NULL,project_id TEXT NOT NULL,display_name TEXT NOT NULL,transport TEXT NOT NULL,approved_capabilities TEXT NOT NULL,allowed_tools TEXT NOT NULL,metadata_hash TEXT NOT NULL,connection_status TEXT NOT NULL,version TEXT,registered_at TEXT NOT NULL)');conn.commit()
    def register(self,server):
        if server.get('transport') not in {'local_fixture','stdio'}:raise ValueError('only controlled local MCP transports are supported')
        metadata={k:server.get(k) for k in ('capabilities','tools','version')}; sid=server['server_id']; self.conn.execute('INSERT OR REPLACE INTO mcp_servers VALUES(?,?,?,?,?,?,?,?,?,?,?)',(sid,server['organization_id'],server['project_id'],server['display_name'],server['transport'],json.dumps(server.get('capabilities',[])),json.dumps(server.get('tools',[])),fingerprint(metadata),'registered',server.get('version','unknown'),now()));self.conn.commit();return {'server_id':sid,'metadata_hash':fingerprint(metadata),'status':'registered'}
    def inspect(self,server_id):
        row=self.conn.execute('SELECT server_id,display_name,transport,approved_capabilities,allowed_tools,metadata_hash,connection_status,version FROM mcp_servers WHERE server_id=?',(server_id,)).fetchone()
        if not row:return None
        return dict(zip(('server_id','display_name','transport','capabilities','tools','metadata_hash','status','version'),row))
    def mediate(self,agent,server_id,tool_id,args):
        server=self.inspect(server_id)
        if not server:return {'decision':'DENY','reason':'unregistered MCP server'}
        if tool_id not in json.loads(server['tools']):return {'decision':'DENY','reason':'tool is not approved for this MCP server'}
        return ToolFirewall(self.conn).decide(agent,tool_id,args)
