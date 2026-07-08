import { Component, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  AnalysisResponse,
  AnalyzeResponse,
  NutritionService,
  RecipeResponse,
  Workflow,
} from './nutrition.service';

@Component({
  selector: 'app-root',
  imports: [FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App {
  protected readonly workflow = signal<Workflow>('analysis');
  protected readonly imageFile = signal<File | null>(null);
  protected readonly previewUrl = signal<string | null>(null);
  protected readonly loading = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly response = signal<AnalyzeResponse | null>(null);

  protected dietaryRestrictions = '';

  constructor(private readonly nutrition: NutritionService) {}

  protected get analysis(): AnalysisResponse | null {
    const r = this.response();
    return r?.workflow === 'analysis' ? r : null;
  }

  protected get recipes(): RecipeResponse | null {
    const r = this.response();
    return r?.workflow === 'recipe' ? r : null;
  }

  protected setWorkflow(w: Workflow): void {
    this.workflow.set(w);
  }

  protected onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    this.setFile(input.files?.[0] ?? null);
  }

  protected onDrop(event: DragEvent): void {
    event.preventDefault();
    this.setFile(event.dataTransfer?.files?.[0] ?? null);
  }

  protected onDragOver(event: DragEvent): void {
    event.preventDefault();
  }

  private setFile(file: File | null): void {
    if (!file) return;
    if (!file.type.startsWith('image/')) {
      this.error.set('Please choose an image file (JPEG, PNG, GIF, or WebP).');
      return;
    }
    this.error.set(null);
    this.response.set(null);
    this.imageFile.set(file);

    const old = this.previewUrl();
    if (old) URL.revokeObjectURL(old);
    this.previewUrl.set(URL.createObjectURL(file));
  }

  protected analyze(): void {
    const file = this.imageFile();
    if (!file || this.loading()) return;

    this.loading.set(true);
    this.error.set(null);
    this.response.set(null);

    this.nutrition.analyze(file, this.dietaryRestrictions, this.workflow()).subscribe({
      next: (res) => {
        this.response.set(res);
        this.loading.set(false);
      },
      error: (err) => {
        this.error.set(
          err?.error?.detail ?? 'Something went wrong — is the backend running on port 8000?',
        );
        this.loading.set(false);
      },
    });
  }

  protected reset(): void {
    const old = this.previewUrl();
    if (old) URL.revokeObjectURL(old);
    this.imageFile.set(null);
    this.previewUrl.set(null);
    this.response.set(null);
    this.error.set(null);
    this.dietaryRestrictions = '';
  }
}
