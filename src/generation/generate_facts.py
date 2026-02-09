import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np

# setup
fake = Faker()
Faker.seed(42)
DATA_DIR = Path("data/raw")

def load_dimensions():
    '''
    Loads the candidates and jobs created in the generate_dimensions file
    '''
    print("Loading dimensions...")
    try:
        cand_df = pd.read_csv(DATA_DIR / "dim_candidates.csv")
        jobs_df = pd.read_csv(DATA_DIR / "dim_jobs.csv")
        return cand_df, jobs_df
    except FileNotFoundError:
        print("Error: You must run generate_dimensions.py first!")
        exit()

def generate_applications(cand_df, jobs_df, n=10000):
    '''
    Links Candidates to Jobs
    '''
    print(f"Generating {n} Applications...")
    
    apps = []
    # weighted list of statuses (most people get rejected)
    statuses = ['Applied', 'Recruiter Screen', 'Hiring Manager Interview', 'Onsite Interview', 'Offer', 'Hired', 'Rejected']
    weights =  [0.1, 0.2, 0.2, 0.15, 0.05, 0.05, 0.25]
    
    candidate_ids = cand_df['candidate_id'].tolist()
    job_ids = jobs_df['job_id'].tolist()
    
    for i in range(n):
        # random date in the last 2 years
        app_date = fake.date_between(start_date='-2y', end_date='today')
        
        app = {
            'application_id': f"APP-{100000+i}",
            'candidate_id': random.choice(candidate_ids),
            'job_id': random.choice(job_ids),
            'application_date': app_date,
            'channel': random.choice(['LinkedIn', 'Referral', 'Website', 'Agency', 'Indeed']),
            'status': random.choices(statuses, weights=weights)[0]
        }
        apps.append(app)
        
    return pd.DataFrame(apps)

def generate_interviews(apps_df):
    '''
    Generates interview scores ONLY for people who reached interview stage
    '''
    print("Generating Interviews...")
    
    # filter for people who made it past the screen
    interview_stages = ['Hiring Manager Interview', 'Onsite Interview', 'Offer', 'Hired']
    interview_apps = apps_df[apps_df['status'].isin(interview_stages)].copy()
    
    interviews = []
    
    for _, row in interview_apps.iterrows():
        # generate 1-3 interviews per application
        num_interviews = random.randint(1, 3)
        
        for i in range(num_interviews):
            # skew scores slightly higher so we don't just have random noise
            score = min(5, max(1, int(np.random.normal(3.5, 1.0))))
            
            interviews.append({
                'interview_id': f"INT-{random.randint(10000, 99999)}",
                'application_id': row['application_id'],
                'interviewer_id': f"EMP-{random.randint(100, 999)}",
                # interview happens 5-20 days after application
                'interview_date': pd.to_datetime(row['application_date']) + timedelta(days=random.randint(5, 20)),
                'score': score
            })
            
    return pd.DataFrame(interviews)

def generate_performance(apps_df):
    '''
    Generates performance reviews ONLY for hired candidates
    '''
    print("Generating Performance Data...")
    
    hires = apps_df[apps_df['status'] == 'Hired'].copy()
    reviews = []
    
    for _, row in hires.iterrows():
        # performance is loosely correlated with interview score
        rating = random.choices([1, 2, 3, 4, 5], weights=[0.05, 0.1, 0.5, 0.25, 0.1])[0]
        
        reviews.append({
            'review_id': f"REV-{random.randint(1000, 9999)}",
            'application_id': row['application_id'],
            'performance_rating': rating,
            'retention_status': 'Active' if rating >= 3 else 'Terminated',
            # review happens 90 days after application (roughly)
            'review_date': pd.to_datetime(row['application_date']) + timedelta(days=90)
        })
        
    return pd.DataFrame(reviews)

if __name__ == "__main__":
    cand_df, jobs_df = load_dimensions()
    
    # 1. Generate Applications (The Funnel)
    df_apps = generate_applications(cand_df, jobs_df)
    df_apps.to_csv(DATA_DIR / "fact_applications.csv", index=False)
    
    # 2. Generate Interviews (Linked to Apps)
    df_interviews = generate_interviews(df_apps)
    df_interviews.to_csv(DATA_DIR / "fact_interviews.csv", index=False)
    
    # 3. Generate Performance (Linked to Hires)
    df_performance = generate_performance(df_apps)
    df_performance.to_csv(DATA_DIR / "fact_performance.csv", index=False)
    
    print("Fact tables created! The Data Warehouse is populated.")