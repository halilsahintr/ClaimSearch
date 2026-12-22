"""Local administrator CLI. Access requires operating-system access to the database."""
import argparse, json
from .accounts import database
def main():
    parser=argparse.ArgumentParser(description="Review user paper requests (does not add papers)")
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("list");p.add_argument("--all",action="store_true")
    p=sub.add_parser("review");p.add_argument("id");p.add_argument("status",choices=["reviewed","rejected","pending"])
    args=parser.parse_args()
    with database() as db:
        if args.command=="list":
            query="SELECT id,topic,detail,link,created,status FROM suggestions"
            if not args.all:query+=" WHERE status='pending'"
            print(json.dumps([dict(r) for r in db.execute(query+" ORDER BY created DESC")],ensure_ascii=False,indent=2))
        else:
            cur=db.execute("UPDATE suggestions SET status=? WHERE id=?",(args.status,args.id))
            if not cur.rowcount:parser.error("Request not found")
            print("Status updated. No paper was added.")
if __name__=="__main__":main()
