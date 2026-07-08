import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

// ---- Types mirroring the backend's Pydantic schemas ----

export interface Vitamin {
  name: string;
  percentage_dv: string;
}

export interface Mineral {
  name: string;
  amount: string;
}

export interface FoodItem {
  name: string;
  portion: string;
  calories: number;
}

export interface NutrientBreakdown {
  protein: string;
  carbohydrates: string;
  fats: string;
  fiber: string;
  vitamins: Vitamin[];
  minerals: Mineral[];
}

export interface NutrientAnalysis {
  dish: string;
  items: FoodItem[];
  total_calories: number;
  nutrients: NutrientBreakdown;
  health_evaluation: string;
  coaching_tips: string[];
}

export interface DetectedIngredients {
  ingredients: string[];
  excluded: string[];
  notes: string;
}

export interface Recipe {
  title: string;
  difficulty: string;
  time_minutes: number;
  ingredients: string[];
  instructions: string[];
  why_it_fits: string;
}

export interface RecipeSuggestions {
  recipes: Recipe[];
  shopping_additions: string[];
}

export interface AnalysisResponse {
  workflow: 'analysis';
  result: NutrientAnalysis;
  disclaimer: string;
}

export interface RecipeResponse {
  workflow: 'recipe';
  detected: DetectedIngredients;
  result: RecipeSuggestions;
  disclaimer: string;
}

export type AnalyzeResponse = AnalysisResponse | RecipeResponse;
export type Workflow = 'analysis' | 'recipe';

@Injectable({ providedIn: 'root' })
export class NutritionService {
  private readonly http = inject(HttpClient);

  analyze(image: File, dietaryRestrictions: string, workflow: Workflow): Observable<AnalyzeResponse> {
    const form = new FormData();
    form.append('image', image);
    form.append('dietary_restrictions', dietaryRestrictions);
    form.append('workflow', workflow);
    return this.http.post<AnalyzeResponse>('/api/analyze', form);
  }
}
