import { useEffect, useState } from 'react';
import { PRIORITY_LABELS, STATUS_LABELS } from '../utils/format.js';

const SORT_OPTIONS = [
  ['-created_at', 'Newest first'],
  ['created_at', 'Oldest first'],
  ['due_at', 'Due soonest'],
  ['-priority', 'Priority high→low'],
  ['-updated_at', 'Recently updated'],
  ['title', 'Title A–Z'],
];

// `values` holds the current URL params; `onChange(key, value)` updates one of them.
export default function TicketFilters({
  values,
  categories,
  assignees,
  isStaff,
  onChange,
  onSearch,
  onClear,
}) {
  // The search box only applies on submit, so it keeps its own text while typing.
  const [searchText, setSearchText] = useState(values.q);
  useEffect(() => setSearchText(values.q), [values.q]);

  function handleSearch(event) {
    event.preventDefault();
    onSearch(searchText.trim());
  }

  return (
    <div className="card filters">
      <form className="search-form" onSubmit={handleSearch}>
        <input
          type="search"
          placeholder="Search title or description"
          aria-label="Search tickets"
          data-testid="ticket-search-input"
          value={searchText}
          onChange={(event) => setSearchText(event.target.value)}
        />
        <button type="submit" className="btn btn-primary" data-testid="ticket-search-submit">
          Search
        </button>
      </form>

      <div className="filter-row">
        <label>
          Status
          <select data-testid="filter-status" value={values.status} onChange={(e) => onChange('status', e.target.value)}>
            <option value="">All</option>
            {Object.entries(STATUS_LABELS).map(([value, label]) => (
              <option key={value} value={value}>{label}</option>
            ))}
          </select>
        </label>

        <label>
          Priority
          <select data-testid="filter-priority" value={values.priority} onChange={(e) => onChange('priority', e.target.value)}>
            <option value="">All</option>
            {Object.entries(PRIORITY_LABELS).map(([value, label]) => (
              <option key={value} value={value}>{label}</option>
            ))}
          </select>
        </label>

        <label>
          Category
          <select data-testid="filter-category" value={values.category_id} onChange={(e) => onChange('category_id', e.target.value)}>
            <option value="">All</option>
            {categories.map((category) => (
              <option key={category.id} value={category.id}>{category.name}</option>
            ))}
          </select>
        </label>

        {isStaff && (
          <label>
            Assignee
            <select data-testid="filter-assignee" value={values.assignee} onChange={(e) => onChange('assignee', e.target.value)}>
              <option value="">Any</option>
              <option value="me">Me</option>
              <option value="unassigned">Unassigned</option>
              {assignees.map((person) => (
                <option key={person.id} value={person.id}>{person.full_name}</option>
              ))}
            </select>
          </label>
        )}

        <label>
          Sort by
          <select data-testid="sort-select" value={values.sort} onChange={(e) => onChange('sort', e.target.value)}>
            {SORT_OPTIONS.map(([value, label]) => (
              <option key={value} value={value}>{label}</option>
            ))}
          </select>
        </label>

        <label className="checkbox-label">
          <input
            type="checkbox"
            data-testid="filter-overdue"
            checked={values.overdue === 'true'}
            onChange={(e) => onChange('overdue', e.target.checked ? 'true' : '')}
          />
          Overdue only
        </label>

        <button type="button" className="btn" data-testid="filter-clear" onClick={onClear}>
          Clear filters
        </button>
      </div>
    </div>
  );
}
