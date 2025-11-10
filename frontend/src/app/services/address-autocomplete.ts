import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, map } from 'rxjs';

export interface AddressSuggestion {
  properties: {
    label: string;
    city: string;
    postcode: string;
  };
}

export interface AddressApiResponse {
  features: AddressSuggestion[];
}

@Injectable({
  providedIn: 'root',
})
export class AddressAutocomplete {
  private http = inject(HttpClient);
  private readonly API_URL = 'https://api-adresse.data.gouv.fr/search/';

  searchAddresses(query: string, limit: number = 5): Observable<AddressSuggestion[]> {
    if (!query || query.trim().length === 0) {
      return new Observable(observer => {
        observer.next([]);
        observer.complete();
      });
    }

    return this.http.get<AddressApiResponse>(this.API_URL, {
      params: {
        q: query,
        limit: limit.toString()
      }
    }).pipe(
      map(response => response.features)
    );
  }
}
