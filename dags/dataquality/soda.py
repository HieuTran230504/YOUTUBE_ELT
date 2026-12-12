import logging
from airflow.operators.bash import BashOperator


logger = logging.getLogger(__name__)

SODA_PATH = "/opt/airflow/include/soda"
DATASOURCE = "pg_datasource"


def yt_elt_data_quality(schema):
    """
    This function creates a BashOperator to run Soda SQL data quality checks on a given schema.
    
    :param schema: The database schema to run the data quality checks against.
    :return: A BashOperator that executes the Soda SQL command.
    """
    try:
        task = BashOperator(
            task_id=f"soda_test_{schema}",
            bash_command=f"soda scan -d {DATASOURCE} -c {SODA_PATH}/configuration.yml -v SCHEMA={schema} {SODA_PATH}/checks.yml",
        )
        return task
    
    except Exception as e:
        logger.error(f"Error running data quality checks for schema: {schema}")
        raise e