import Icon from './Icon'

export default function Stepper({ value, max, onChange, label = 'Số lượng' }) {
  return (
    <div className="stepper" role="group" aria-label={label}>
      <button type="button" aria-label="Giảm số lượng" disabled={value <= 1} onClick={() => onChange(value - 1)}><Icon name="minus" size={16} /></button>
      <output>{value}</output>
      <button type="button" aria-label="Tăng số lượng" disabled={value >= max} onClick={() => onChange(value + 1)}><Icon name="plus" size={16} /></button>
    </div>
  )
}
