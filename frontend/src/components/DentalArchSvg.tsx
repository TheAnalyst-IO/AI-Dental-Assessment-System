export interface ToothInfo {
  code: string;
  name: string;
  arch: 'upper' | 'lower';
  group: 'Incisor' | 'Canine' | 'Premolar' | 'Molar';
  anatomyNote: string;
  x: number;
  y: number;
}

// Permanent arch coordinates (FDI notation for educational anatomy only — NOT AI dataset labels).
export const DENTAL_ARCH_TEETH: ToothInfo[] = [
  // Upper arch (right to left from viewer's perspective: 18..11, 21..28)
  { code: '18', name: 'Upper Right Third Molar', arch: 'upper', group: 'Molar', anatomyNote: 'Posterior chewing tooth with occlusal grooves that can trap plaque.', x: 74, y: 158 },
  { code: '17', name: 'Upper Right Second Molar', arch: 'upper', group: 'Molar', anatomyNote: 'Broad occlusal table with multiple pits and fissures.', x: 82, y: 124 },
  { code: '16', name: 'Upper Right First Molar', arch: 'upper', group: 'Molar', anatomyNote: 'Key chewing molar with deep occlusal pits; commonly monitored for early enamel change.', x: 96, y: 92 },
  { code: '15', name: 'Upper Right Second Premolar', arch: 'upper', group: 'Premolar', anatomyNote: 'Transitional grinding tooth with two cusps and a central groove.', x: 118, y: 65 },
  { code: '14', name: 'Upper Right First Premolar', arch: 'upper', group: 'Premolar', anatomyNote: 'Bicuspid supporting tearing and chewing function.', x: 146, y: 46 },
  { code: '13', name: 'Upper Right Canine', arch: 'upper', group: 'Canine', anatomyNote: 'Pointed cusp designed for guiding occlusion and tearing food.', x: 178, y: 34 },
  { code: '12', name: 'Upper Right Lateral Incisor', arch: 'upper', group: 'Incisor', anatomyNote: 'Narrow anterior tooth supporting speech and incising food.', x: 212, y: 26 },
  { code: '11', name: 'Upper Right Central Incisor', arch: 'upper', group: 'Incisor', anatomyNote: 'Prominent anterior tooth with thin enamel near the incisal edge.', x: 248, y: 23 },
  { code: '21', name: 'Upper Left Central Incisor', arch: 'upper', group: 'Incisor', anatomyNote: 'Prominent anterior tooth; easy to inspect visually for enamel opacity.', x: 292, y: 23 },
  { code: '22', name: 'Upper Left Lateral Incisor', arch: 'upper', group: 'Incisor', anatomyNote: 'Anterior incisor flanking the central incisor.', x: 328, y: 26 },
  { code: '23', name: 'Upper Left Canine', arch: 'upper', group: 'Canine', anatomyNote: 'Strong-rooted corner tooth guiding lateral jaw movement.', x: 362, y: 34 },
  { code: '24', name: 'Upper Left First Premolar', arch: 'upper', group: 'Premolar', anatomyNote: 'Two-cusped tooth between canine and molars.', x: 394, y: 46 },
  { code: '25', name: 'Upper Left Second Premolar', arch: 'upper', group: 'Premolar', anatomyNote: 'Premolar assisting in crushing food before molar grinding.', x: 422, y: 65 },
  { code: '26', name: 'Upper Left First Molar', arch: 'upper', group: 'Molar', anatomyNote: 'Major posterior molar with deep grooves and interproximal contacts.', x: 444, y: 92 },
  { code: '27', name: 'Upper Left Second Molar', arch: 'upper', group: 'Molar', anatomyNote: 'Broad chewing tooth located near the posterior cheek.', x: 458, y: 124 },
  { code: '28', name: 'Upper Left Third Molar', arch: 'upper', group: 'Molar', anatomyNote: 'Posterior molar often difficult to reach during brushing.', x: 466, y: 158 },

  // Lower arch (48..41, 31..38)
  { code: '48', name: 'Lower Right Third Molar', arch: 'lower', group: 'Molar', anatomyNote: 'Posterior mandibular molar with variable groove anatomy.', x: 74, y: 212 },
  { code: '47', name: 'Lower Right Second Molar', arch: 'lower', group: 'Molar', anatomyNote: 'Wide occlusal surface supporting heavy chewing forces.', x: 82, y: 246 },
  { code: '46', name: 'Lower Right First Molar', arch: 'lower', group: 'Molar', anatomyNote: 'First permanent molar with prominent pits and fissures.', x: 96, y: 278 },
  { code: '45', name: 'Lower Right Second Premolar', arch: 'lower', group: 'Premolar', anatomyNote: 'Posterior premolar bridging anterior and molar segments.', x: 118, y: 305 },
  { code: '44', name: 'Lower Right First Premolar', arch: 'lower', group: 'Premolar', anatomyNote: 'Small grinding tooth with prominent buccal cusp.', x: 146, y: 324 },
  { code: '43', name: 'Lower Right Canine', arch: 'lower', group: 'Canine', anatomyNote: 'Corner tooth with long root supporting arch stability.', x: 178, y: 336 },
  { code: '42', name: 'Lower Right Lateral Incisor', arch: 'lower', group: 'Incisor', anatomyNote: 'Slender lower front tooth bordering the canine.', x: 212, y: 344 },
  { code: '41', name: 'Lower Right Central Incisor', arch: 'lower', group: 'Incisor', anatomyNote: 'Smallest permanent tooth; interproximal areas collect tartar easily.', x: 248, y: 347 },
  { code: '31', name: 'Lower Left Central Incisor', arch: 'lower', group: 'Incisor', anatomyNote: 'Slender anterior tooth near the salivary gland ducts.', x: 292, y: 347 },
  { code: '32', name: 'Lower Left Lateral Incisor', arch: 'lower', group: 'Incisor', anatomyNote: 'Narrow incisor supporting biting and speech.', x: 328, y: 344 },
  { code: '33', name: 'Lower Left Canine', arch: 'lower', group: 'Canine', anatomyNote: 'Sturdy corner tooth guiding occlusion.', x: 362, y: 336 },
  { code: '34', name: 'Lower Left First Premolar', arch: 'lower', group: 'Premolar', anatomyNote: 'Transitional premolar with compact occlusal groove.', x: 394, y: 324 },
  { code: '35', name: 'Lower Left Second Premolar', arch: 'lower', group: 'Premolar', anatomyNote: 'Premolar assisting in breaking down food particles.', x: 422, y: 305 },
  { code: '36', name: 'Lower Left First Molar', arch: 'lower', group: 'Molar', anatomyNote: 'Key chewing tooth; occlusal pits are frequent sites of early enamel change.', x: 444, y: 278 },
  { code: '37', name: 'Lower Left Second Molar', arch: 'lower', group: 'Molar', anatomyNote: 'Posterior molar bearing significant occlusal load.', x: 458, y: 246 },
  { code: '38', name: 'Lower Left Third Molar', arch: 'lower', group: 'Molar', anatomyNote: 'Back-most molar requiring careful hygiene access.', x: 466, y: 212 },
];

const CONDITION_COLORS: Record<string, { fill: string; stroke: string; lesion: string | null }> = {
  healthy: { fill: '#ecfdf5', stroke: '#10b981', lesion: null },
  early_caries: { fill: '#fffbeb', stroke: '#d97706', lesion: '#f59e0b' },
  moderate_caries: { fill: '#fff7ed', stroke: '#ea580c', lesion: '#ea580c' },
  advanced_caries: { fill: '#fff1f2', stroke: '#e11d48', lesion: '#be123c' },
};

export function DentalArchSvg({
  selectedToothCode,
  highlightedToothCode,
  highlightedCondition,
  onSelectTooth,
}: {
  selectedToothCode: string;
  highlightedToothCode?: string | null;
  highlightedCondition?: string | null;
  onSelectTooth: (code: string) => void;
}) {
  return (
    <div className="w-full overflow-x-auto">
      <svg
        viewBox="0 0 540 380"
        className="mx-auto w-full max-w-[540px] select-none"
        role="img"
        aria-label="Interactive 2D educational dental arch diagram"
      >
        {/* Arch guide background */}
        <path
          d="M 56 172 C 56 10, 484 10, 484 172"
          fill="none"
          stroke="#dbe7f3"
          strokeWidth="22"
          strokeLinecap="round"
        />
        <path
          d="M 56 202 C 56 364, 484 364, 484 202"
          fill="none"
          stroke="#dbe7f3"
          strokeWidth="22"
          strokeLinecap="round"
        />

        {/* Midline & labels */}
        <line x1="270" y1="8" x2="270" y2="366" stroke="#cbd5e1" strokeDasharray="4 4" strokeWidth="1" />
        <text x="270" y="138" textAnchor="middle" className="fill-slate-400 text-[11px] font-semibold uppercase tracking-wider">
          Maxillary (Upper Arch)
        </text>
        <text x="270" y="190" textAnchor="middle" className="fill-sky-700 text-[10px] font-medium">
          Simulated Educational Diagram — Not Patient Anatomy
        </text>
        <text x="270" y="242" textAnchor="middle" className="fill-slate-400 text-[11px] font-semibold uppercase tracking-wider">
          Mandibular (Lower Arch)
        </text>

        {DENTAL_ARCH_TEETH.map((tooth) => {
          const isSelected = tooth.code === selectedToothCode;
          const isHighlighted = tooth.code === highlightedToothCode;
          const palette =
            isHighlighted && highlightedCondition
              ? CONDITION_COLORS[highlightedCondition] || CONDITION_COLORS.early_caries
              : null;

          const size = tooth.group === 'Molar' ? 16 : tooth.group === 'Premolar' ? 13.5 : 12;
          const fill = palette ? palette.fill : isSelected ? '#e0f2fe' : '#ffffff';
          const stroke = palette ? palette.stroke : isSelected ? '#0284c7' : '#94a3b8';

          return (
            <g
              key={tooth.code}
              className="cursor-pointer outline-none"
              role="button"
              tabIndex={0}
              aria-label={`Tooth ${tooth.code}: ${tooth.name}`}
              onClick={() => onSelectTooth(tooth.code)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault();
                  onSelectTooth(tooth.code);
                }
              }}
            >
              {isSelected ? (
                <circle cx={tooth.x} cy={tooth.y} r={size + 5} fill="none" stroke="#0ea5e9" strokeWidth="2.5" opacity="0.65" />
              ) : null}
              <rect
                x={tooth.x - size}
                y={tooth.y - size}
                width={size * 2}
                height={size * 2}
                rx={tooth.group === 'Molar' ? 7 : 9}
                fill={fill}
                stroke={stroke}
                strokeWidth={isSelected || isHighlighted ? 2.2 : 1.3}
              />
              <text
                x={tooth.x}
                y={tooth.y + 3.5}
                textAnchor="middle"
                className="pointer-events-none fill-slate-900 text-[9.5px] font-semibold"
              >
                {tooth.code}
              </text>
              {palette?.lesion ? (
                <circle
                  cx={tooth.x + size - 3}
                  cy={tooth.y - size + 3}
                  r={highlightedCondition === 'advanced_caries' ? 5.2 : 4.2}
                  fill={palette.lesion}
                  stroke="#ffffff"
                  strokeWidth="1.5"
                />
              ) : null}
            </g>
          );
        })}
      </svg>
    </div>
  );
}
