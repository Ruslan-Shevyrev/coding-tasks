import uvicorn
from fastapi import BackgroundTasks, FastAPI, status
import time


app = FastAPI()


def run():
    print("start")
    time.sleep(5)
    print("done")


@app.get("/", status_code=status.HTTP_202_ACCEPTED)
async def read_root(background_tasks: BackgroundTasks):
    background_tasks.add_task(run)
    return {"status": "accepted"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
