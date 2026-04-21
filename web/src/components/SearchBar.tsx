import "./SearchBar.css";

type Props = {
  value: string;
  onChange: (v: string) => void;
  onSubmit: () => void;
  disabled: boolean;
  topK: number;
  onTopKChange: (k: number) => void;
};

export function SearchBar({ value, onChange, onSubmit, disabled, topK, onTopKChange }: Props) {
  return (
    <form
      className="search-bar"
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit();
      }}
    >
      <label className="search-bar-label" htmlFor="q">
        Search courses
      </label>
      <div className="search-bar-row">
        <input
          id="q"
          className="search-bar-input"
          type="search"
          placeholder="e.g. machine learning, ethics, data visualization…"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled}
          autoComplete="off"
        />
        <button className="search-bar-submit" type="submit" disabled={disabled || !value.trim()}>
          {disabled ? "Searching…" : "Search"}
        </button>
      </div>
      <div className="search-bar-meta">
        <label className="search-bar-topk">
          Results
          <select
            value={topK}
            onChange={(e) => onTopKChange(Number(e.target.value))}
            disabled={disabled}
          >
            {[5, 10, 15, 20, 30].map((n) => (
              <option key={n} value={n}>
                {n}
              </option>
            ))}
          </select>
        </label>
      </div>
    </form>
  );
}
