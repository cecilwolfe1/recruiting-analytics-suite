import pandas as pd
from faker import Faker
import random
import numpy as np
from pathlib import Path

# initialize Faker
fake = Faker()
# ensures we get the same "random" data every time
Faker.seed(42)

# define paths
DATA_DIR = Path("data")
RAW_DIR = DATA_DIR / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

def generate_jobs(n=50):
    '''
    Generates a list of open requisitions (Jobs)
    '''
    print(f"Generating {n} Job Requisitions...")
    
    departments = ['Engineering', 'Product', 'Sales', 'Marketing', 'HR', 'Finance']
    levels = ['Junior', 'Mid', 'Senior', 'Staff', 'Principal']
    titles = {
        'Engineering': ['Software Engineer', 'Data Engineer', 'DevOps Engineer'],
        'Product': ['Product Manager', 'Product Owner', 'Analyst'],
        'Sales': ['Account Executive', 'SDR', 'Customer Success'],
        'Marketing': ['Content Marketer', 'SEO Specialist', 'Growth Hacker'],
        'HR': ['Recruiter', 'HRBP', 'Coordinator'],
        'Finance': ['Financial Analyst', 'Controller', 'Accountant']
    }
    
    jobs = []
    for i in range(n):
        dept = random.choice(departments)
        title = random.choice(titles[dept])
        level = random.choice(levels)
        
        # general salary logic based on level
        base_salary = {
            'Junior': random.randint(60000, 90000),
            'Mid': random.randint(90000, 130000),
            'Senior': random.randint(130000, 170000),
            'Staff': random.randint(170000, 220000),
            'Principal': random.randint(220000, 300000)
        }
        
        job = {
            'job_id': f"JOB-{1000+i}",
            'title': f"{level} {title}",
            'department': dept,
            'level': level,
            'salary_band_low': base_salary[level],
            'salary_band_high': base_salary[level] + 30000,
            'hiring_manager': fake.name()
        }
        jobs.append(job)
        
    return pd.DataFrame(jobs)

def generate_candidates(n=2000):
    '''
    Generates a pool of candidates
    '''
    print(f"Generating {n} Candidates...")
    
    candidates = []
    degrees = ['BS Computer Science', 'BA Communications', 'MBA', 'PhD Data Science', 'BS Mathematics', 'None']
    schools = ['State University', 'Ivy League', 'Bootcamp', 'Online Course', 'Community College']
    
    for i in range(n):
        candidate = {
            'candidate_id': f"CAND-{10000+i}",
            'name': fake.name(),
            'email': fake.email(),
            'city': fake.city(),
            'degree': random.choices(degrees, weights=[0.3, 0.3, 0.1, 0.05, 0.1, 0.15])[0],
            'school': random.choice(schools),
            'years_experience': max(0, int(np.random.normal(5, 3))) # Bell curve around 5 years exp
        }
        candidates.append(candidate)
        
    return pd.DataFrame(candidates)

if __name__ == "__main__":
    # 1. generate Jobs
    df_jobs = generate_jobs(50)
    df_jobs.to_csv(RAW_DIR / "dim_jobs.csv", index=False)
    
    # 2. generate Candidates
    df_candidates = generate_candidates(2000)
    df_candidates.to_csv(RAW_DIR / "dim_candidates.csv", index=False)
    
    print("✅ Dimension tables created in data/raw/")