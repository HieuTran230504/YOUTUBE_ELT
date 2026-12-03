from airflow import DAG
import pendulum
from datetime import datetime, timedelta
from api.video_stats import get_playlist_id, get_video_ids, extract_video_data, save_data_to_json
from datawarehouse.dwh import core_table, staging_table

# Define the local timezone
local_tz = pendulum.timezone("Asia/Ho_Chi_Minh")

# Default Args
default_args = {
    "owner": "dataengineers",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "email": "data@engineers.com",
    # 'retries': 1,
    # 'retry_delay': timedelta(minutes=5),
    "max_active_runs": 1,
    "dagrun_timeout": timedelta(hours=1),
    "start_date": datetime(2025, 1, 1, tzinfo=local_tz),
    # 'end_date': datetime(2030, 12, 31, tzinfo=local_tz),
}

with DAG(
    dag_id='produce_json',
    default_args=default_args,
    description='A DAG to produce JSON data from YouTube API',
    schedule='0 14 * * *',  # Run daily at 14:00 UTC
    catchup=False
) as dag:

    # Define the tasks
    playlist_id = get_playlist_id()
    video_ids = get_video_ids(playlist_id)
    extracted_data = extract_video_data(video_ids)
    save_to_json_task = save_data_to_json(extracted_data)

    # Define dependencies
    playlist_id >> video_ids >> extracted_data >> save_to_json_task



with DAG(
    dag_id='update_db',
    default_args=default_args,
    description='A DAG to produce JSON file and insert data into both staging and core schemas',
    schedule='0 15 * * *',  # Run daily at 15:00 UTC
    catchup=False
) as dag:

    # Define the tasks
    update_staging = staging_table()
    update_core = core_table()

    # Define dependencies
    update_staging >> update_core
