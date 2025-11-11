import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Observable, catchError, throwError } from 'rxjs';

export interface TechnologyCoverage {
  '2G': boolean;
  '3G': boolean;
  '4G': boolean;
}

export interface CoverageResult {
  [operator: string]: TechnologyCoverage;
}

const API_URL = 'http://localhost:8000';

@Injectable({
  providedIn: 'root',
})
export class CoverageService {
  private http = inject(HttpClient);
  private readonly apiEndpoint = `${API_URL}/api/coverage`;

  getCoverage(address: string): Observable<CoverageResult> {
    return this.http.get<CoverageResult>(this.apiEndpoint, {
      params: { address }
    }).pipe(
      catchError(this.handleError)
    );
  }

  private handleError(error: HttpErrorResponse): Observable<never> {
    let errorMessage: string;

    if (error.status === 0) {
      errorMessage = 'Backend service is unavailable.';
    } else if (error.error instanceof ErrorEvent) {
      errorMessage = error.error.message;
    } else {
      errorMessage = error.error?.detail || error.message || 'A server error occurred';
    }

    console.error('Coverage API Error:', error);
    return throwError(() => new Error(errorMessage));
  }
}