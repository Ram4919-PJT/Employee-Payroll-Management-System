from fastapi import FastAPI

import logging

def log():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler("app_information.log"),
            logging.StreamHandler()
        ]
    )

    return logging.getLogger("EMP_payroll-app")
