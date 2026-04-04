export interface Match {
  id: number;
  date: string;
  status: string;
  home_team: string;
  home_logo: string;
  away_team: string;
  away_logo: string;
  league: string;
  league_logo: string;
  venue: string;
}

export interface Prediction {
  type: string;
  statistical: {
    value: string;
    confidence: number;
    reasoning: string;
  };
  ai: {
    value: string;
    confidence: number;
    reasoning: string;
  };
}

export interface League {
  id: number;
  name: string;
  country: string;
  logo: string;
  flag: string;
}

export interface LeagueLeader {
  league_id: number;
  team: string;
  logo: string;
  points: number;
  played: number;
  won: number;
  drawn: number;
  lost: number;
  form: string;
}
