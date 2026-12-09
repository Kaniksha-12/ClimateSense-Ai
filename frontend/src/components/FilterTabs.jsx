const LABELS = {
  all: 'All',
  flood: 'Flood',
  drought: 'Drought',
  heatwave: 'Heatwave',
  air_quality: 'Air Quality',
}

const defaultTypes = ['flood', 'drought', 'heatwave', 'air_quality']

function FilterTabs({ value, onChange, label = 'Filter by risk type', types = defaultTypes }) {
  const options = ['all', ...types.filter((type, index) => types.indexOf(type) === index)]

  return (
    <div className="filter-tabs" role="group" aria-label={label}>
      {options.map((option) => (
        <button
          aria-pressed={value === option}
          className={value === option ? 'selected' : ''}
          key={option}
          onClick={() => onChange(option)}
          type="button"
        >
          {LABELS[option] ?? option}
        </button>
      ))}
    </div>
  )
}

export default FilterTabs
