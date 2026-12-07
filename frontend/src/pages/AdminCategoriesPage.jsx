import { useEffect, useState } from 'react';
import {
  createCategory,
  deleteCategory,
  listCategories,
  updateCategory,
} from '../api/categories.js';
import ErrorMessage from '../components/ErrorMessage.jsx';
import Spinner from '../components/Spinner.jsx';

export default function AdminCategoriesPage() {
  const [categories, setCategories] = useState(null);
  const [error, setError] = useState('');
  const [newName, setNewName] = useState('');
  const [newDescription, setNewDescription] = useState('');
  // Inline editing: which row is being edited and its draft values.
  const [editingId, setEditingId] = useState(null);
  const [draft, setDraft] = useState({ name: '', description: '' });

  useEffect(() => {
    listCategories().then(setCategories).catch((err) => setError(err.message));
  }, []);

  const sortByName = (items) => [...items].sort((a, b) => a.name.localeCompare(b.name));

  async function handleAdd(event) {
    event.preventDefault();
    setError('');
    try {
      const created = await createCategory({
        name: newName,
        description: newDescription || null,
      });
      setCategories((current) => sortByName([...current, created]));
      setNewName('');
      setNewDescription('');
    } catch (err) {
      setError(err.message);
    }
  }

  function startEdit(category) {
    setEditingId(category.id);
    setDraft({ name: category.name, description: category.description ?? '' });
  }

  async function handleSave(id) {
    setError('');
    try {
      const saved = await updateCategory(id, {
        name: draft.name,
        description: draft.description || null,
      });
      setCategories((current) => sortByName(current.map((item) => (item.id === id ? saved : item))));
      setEditingId(null);
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDelete(category) {
    if (!window.confirm(`Delete category "${category.name}"?`)) return;
    setError('');
    try {
      await deleteCategory(category.id);
      setCategories((current) => current.filter((item) => item.id !== category.id));
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div data-testid="admin-categories-page">
      <h1>Categories</h1>
      <ErrorMessage message={error} testId="admin-categories-error" />

      <form className="card inline-form" data-testid="category-form" onSubmit={handleAdd}>
        <input
          type="text"
          required
          placeholder="Name"
          aria-label="Category name"
          data-testid="category-name-input"
          value={newName}
          onChange={(e) => setNewName(e.target.value)}
        />
        <input
          type="text"
          placeholder="Description (optional)"
          aria-label="Category description"
          data-testid="category-description-input"
          value={newDescription}
          onChange={(e) => setNewDescription(e.target.value)}
        />
        <button type="submit" className="btn btn-primary" data-testid="category-add-button">Add</button>
      </form>

      {!categories ? (
        <Spinner />
      ) : (
        <div className="card table-wrap">
          <table data-testid="categories-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Description</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {categories.map((category) => {
                const editing = editingId === category.id;
                return (
                  <tr key={category.id} data-testid="category-row" data-category-name={category.name}>
                    <td>
                      {editing ? (
                        <input
                          type="text"
                          aria-label="Edit name"
                          data-testid="category-edit-name-input"
                          value={draft.name}
                          onChange={(e) => setDraft({ ...draft, name: e.target.value })}
                        />
                      ) : (
                        category.name
                      )}
                    </td>
                    <td>
                      {editing ? (
                        <input
                          type="text"
                          aria-label="Edit description"
                          data-testid="category-edit-description-input"
                          value={draft.description}
                          onChange={(e) => setDraft({ ...draft, description: e.target.value })}
                        />
                      ) : (
                        category.description
                      )}
                    </td>
                    <td className="row-actions">
                      {editing ? (
                        <>
                          <button type="button" className="btn btn-small btn-primary" data-testid="category-save-button" onClick={() => handleSave(category.id)}>
                            Save
                          </button>
                          <button type="button" className="btn btn-small" data-testid="category-cancel-button" onClick={() => setEditingId(null)}>
                            Cancel
                          </button>
                        </>
                      ) : (
                        <>
                          <button type="button" className="btn btn-small" data-testid="category-edit-button" onClick={() => startEdit(category)}>
                            Edit
                          </button>
                          <button type="button" className="btn btn-small btn-danger" data-testid="category-delete-button" onClick={() => handleDelete(category)}>
                            Delete
                          </button>
                        </>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
