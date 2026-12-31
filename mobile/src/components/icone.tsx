import Svg, { Circle, Path } from "react-native-svg";

const TRACES = {
  retour: ["M14.5 5.5 8 12l6.5 6.5"],
  fermer: ["M6.5 6.5l11 11M17.5 6.5l-11 11"],
  partager: [
    "M12 14.5V3.8M8.2 7.2 12 3.5l3.8 3.7",
    "M8 10.5H6.5A1.5 1.5 0 0 0 5 12v7a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 19 19v-7a1.5 1.5 0 0 0-1.5-1.5H16",
  ],
  reglages: ["M4 8h8.2M17.8 8H20M4 16h2.2M11.8 16H20"],
  ouvrir: [
    "M9.5 5.5H7A1.5 1.5 0 0 0 5.5 7v10A1.5 1.5 0 0 0 7 18.5h10a1.5 1.5 0 0 0 1.5-1.5v-2.5",
    "M13.5 5.5h5v5M18.2 5.8 11.5 12.5",
  ],
  fait: ["M5.5 12.5l4.2 4.2L18.5 7.8"],
  plus: ["M12 5.5v13M5.5 12h13"],
};

export type NomIcone = keyof typeof TRACES;

type Props = { nom: NomIcone; couleur: string; taille?: number; trait?: number };

export function Icone({ nom, couleur, taille = 24, trait = 1.8 }: Props) {
  return (
    <Svg
      width={taille}
      height={taille}
      viewBox="0 0 24 24"
      fill="none"
      stroke={couleur}
      strokeWidth={trait}
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {TRACES[nom].map((trace) => (
        <Path key={trace} d={trace} />
      ))}
      {nom === "reglages" && (
        <>
          <Circle cx={15} cy={8} r={2.8} />
          <Circle cx={9} cy={16} r={2.8} />
        </>
      )}
    </Svg>
  );
}
