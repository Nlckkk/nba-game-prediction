import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

teams = [
    'Lakers', 'Celtics', 'Warriors', 'Heat', 'Nets', 'Bucks',
    'Clippers', '76ers', 'Nuggets', 'Suns', 'Mavericks', 'Raptors',
    'Jazz', 'Hawks', 'Knicks', 'Trail Blazers', 'Grizzlies', 'Bulls',
    'Hornets', 'Pacers', 'Wizards', 'Kings', 'Spurs', 'Pelicans',
    'Thunder', 'Timberwolves', 'Magic', 'Pistons', 'Cavaliers', 'Rockets'
]

team_strength = {team: np.random.normal(1500, 100) for team in teams}

n_games = 15000
games_data = []

for i in range(n_games):
    home_team = np.random.choice(teams)
    away_teams = [t for t in teams if t != home_team]
    away_team = np.random.choice(away_teams)

    home_rating = team_strength[home_team]
    away_rating = team_strength[away_team]

    home_advantage = 50

    rating_diff = (home_rating + home_advantage) - away_rating
    home_win_prob = 1 / (1 + 10 ** (-rating_diff / 400))

    home_ppg = np.random.normal(110 + (home_rating - 1500) / 10, 5)
    away_ppg = np.random.normal(110 + (away_rating - 1500) / 10, 5)

    home_fg_pct = np.random.normal(0.46 + (home_rating - 1500) / 10000, 0.02)
    away_fg_pct = np.random.normal(0.46 + (away_rating - 1500) / 10000, 0.02)

    home_3p_pct = np.random.normal(0.36 + (home_rating - 1500) / 15000, 0.025)
    away_3p_pct = np.random.normal(0.36 + (away_rating - 1500) / 15000, 0.025)

    home_ft_pct = np.random.normal(0.76 + (home_rating - 1500) / 20000, 0.02)
    away_ft_pct = np.random.normal(0.76 + (away_rating - 1500) / 20000, 0.02)

    home_rebounds = np.random.normal(44 + (home_rating - 1500) / 50, 3)
    away_rebounds = np.random.normal(44 + (away_rating - 1500) / 50, 3)

    home_assists = np.random.normal(24 + (home_rating - 1500) / 60, 2)
    away_assists = np.random.normal(24 + (away_rating - 1500) / 60, 2)

    home_turnovers = np.random.normal(14 - (home_rating - 1500) / 100, 2)
    away_turnovers = np.random.normal(14 - (away_rating - 1500) / 100, 2)

    home_steals = np.random.normal(7.5 + (home_rating - 1500) / 200, 1)
    away_steals = np.random.normal(7.5 + (away_rating - 1500) / 200, 1)

    home_blocks = np.random.normal(4.5 + (home_rating - 1500) / 300, 1)
    away_blocks = np.random.normal(4.5 + (away_rating - 1500) / 300, 1)

    home_rest_days = np.random.choice([0, 1, 2, 3, 4, 5], p=[0.05, 0.5, 0.25, 0.1, 0.05, 0.05])
    away_rest_days = np.random.choice([0, 1, 2, 3, 4, 5], p=[0.05, 0.5, 0.25, 0.1, 0.05, 0.05])

    home_recent_form = np.clip(np.random.normal((home_rating - 1400) / 200, 0.15), 0, 1)
    away_recent_form = np.clip(np.random.normal((away_rating - 1400) / 200, 0.15), 0, 1)

    home_win = np.random.random() < home_win_prob

    games_data.append({
        'home_team': home_team,
        'away_team': away_team,
        'home_ppg': home_ppg,
        'away_ppg': away_ppg,
        'home_fg_pct': home_fg_pct,
        'away_fg_pct': away_fg_pct,
        'home_3p_pct': home_3p_pct,
        'away_3p_pct': away_3p_pct,
        'home_ft_pct': home_ft_pct,
        'away_ft_pct': away_ft_pct,
        'home_rebounds': home_rebounds,
        'away_rebounds': away_rebounds,
        'home_assists': home_assists,
        'away_assists': away_assists,
        'home_turnovers': home_turnovers,
        'away_turnovers': away_turnovers,
        'home_steals': home_steals,
        'away_steals': away_steals,
        'home_blocks': home_blocks,
        'away_blocks': away_blocks,
        'home_rest_days': home_rest_days,
        'away_rest_days': away_rest_days,
        'home_recent_form': home_recent_form,
        'away_recent_form': away_recent_form,
        'home_win': int(home_win)
    })

df = pd.DataFrame(games_data)

df.to_csv('nba_games_dataset.csv', index=False)

print(f"Dataset created successfully!")
print(f"Total games: {len(df)}")
print(f"Number of features: {len(df.columns) - 1}")
print(f"Home wins: {df['home_win'].sum()}")
print(f"Away wins: {len(df) - df['home_win'].sum()}")
print(f"\nFirst few rows:")
print(df.head())
