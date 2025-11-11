import { Component, inject, signal, output } from '@angular/core';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import { of } from 'rxjs';
import { debounceTime, distinctUntilChanged, switchMap } from 'rxjs/operators';
import { CommonModule } from '@angular/common';
import { AddressAutocomplete, AddressSuggestion } from '../services/address-autocomplete';

@Component({
  selector: 'app-search-bar',
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './search-bar.html',
  styleUrl: './search-bar.css',
})
export class SearchBar {
  private addressService = inject(AddressAutocomplete);

  searchControl = new FormControl('');
  suggestions = signal<AddressSuggestion[]>([]);
  showSuggestions = signal(false);

  onSearch = output<string>();

  constructor() {
    // Set up autocomplete with debouncing
    this.searchControl.valueChanges.pipe(
      debounceTime(200),
      distinctUntilChanged(),
      switchMap(query => {
        const trimmedQuery = (query || '').trim();
        if (trimmedQuery.length > 3) {
          return this.addressService.searchAddresses(trimmedQuery, 5);
        }
        return of([]);
      })
    ).subscribe(results => {
      this.suggestions.set(results);
      this.showSuggestions.set(results.length > 0);
    });
  }

  selectSuggestion(suggestion: AddressSuggestion) {
    const address = suggestion.properties.label;
    this.searchControl.setValue(address, { emitEvent: false });
    this.showSuggestions.set(false);
    this.onSearch.emit(address);
  }

  handleSearch() {
    const address = this.searchControl.value;
    if (address && address.trim()) {
      this.onSearch.emit(address.trim());
      this.showSuggestions.set(false);
    }
  }

  hideSuggestions() {
    // Delay to allow click on suggestion
    setTimeout(() => this.showSuggestions.set(false), 200);
  }

  clearSearch() {
    this.searchControl.setValue('');
    this.suggestions.set([]);
    this.showSuggestions.set(false);
  }
}
