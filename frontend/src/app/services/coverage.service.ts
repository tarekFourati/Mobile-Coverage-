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

export interface CoverageRequest {
  address: string;
}

@Injectable({
  providedIn: 'root',
})
export class CoverageService {
  private http = inject(HttpClient);
  private readonly API_URL = 'http://localhost:8000/api/coverage';

  getCoverage(address: string): Observable<CoverageResult> {
    const payload: CoverageRequest = { address };

    return this.http.post<CoverageResult>(this.API_URL, payload).pipe(
      catchError(this.handleError)
    );
  }

  private handleError(error: HttpErrorResponse): Observable<never> {
    let errorMessage: string;

    if (error.error instanceof ErrorEvent) {
      errorMessage = error.error.message;
    } else {
      errorMessage = error.error?.detail || error.message || 'A server error occurred';
    }

    console.error('Coverage API Error:', error);
    return throwError(() => new Error(errorMessage));
  }
}