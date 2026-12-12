app [main!] {
	pf: platform "https://github.com/roc-lang/basic-cli/releases/download/0.28.1/7brgwR8YUqfeGrkdfF1V4GPPN7DnP7ftqub9KcrTEZtr.tar.zst",
	xlsx: "../package/main.roc",
}

import pf.OsStr
import pf.Path
import xlsx.Xlsx

main! : List(OsStr) => Try({}, _)
main! = |_args| {
	table : Xlsx.Table
	table = {
		columns: [
			{ key: "actual", label: "Q2", unit: Unit("USD") },
			{ key: "plan", label: "Q2", unit: Unit("USD") },
		],
		rows: [
			{
				key: "freight",
				label: "=literal",
				cells: [
					{ column: "actual", value: Number({ unscaled: -660, scale: 2 }) },
					{ column: "plan", value: Number({ unscaled: 600, scale: 2 }) },
				],
			},
			{
				key: "stock",
				label: "R&D",
				cells: [
					{ column: "actual", value: Missing("Invoice") },
					{ column: "plan", value: Suppressed },
				],
			},
		].iter(),
	}
	review = Xlsx.chart({ series: ["plan", "actual"] })
	steps = Xlsx.diagram({
		page: { width: 480, height: 120 },
		cards: [
			{ key: "stock", label: "R&D", x: 0, y: 10, width: 120, height: 80 },
			{ key: "freight", label: "Dispatch", x: 200, y: 10, width: 140, height: 80 },
		],
		links: [{ from: "stock", to: "freight" }],
	})
	preview = Xlsx.preview({
		description: "Black square",
		page: { width: 48, height: 48 },
		svg: "<svg xmlns='http://www.w3.org/2000/svg' width='1' height='1'><rect width='1' height='1'/></svg>",
		png: [
			137,
			80,
			78,
			71,
			13,
			10,
			26,
			10,
			0,
			0,
			0,
			13,
			73,
			72,
			68,
			82,
			0,
			0,
			0,
			1,
			0,
			0,
			0,
			1,
			8,
			0,
			0,
			0,
			0,
			58,
			126,
			155,
			85,
			0,
			0,
			0,
			10,
			73,
			68,
			65,
			84,
			120,
			156,
			99,
			96,
			0,
			0,
			0,
			2,
			0,
			1,
			72,
			175,
			164,
			113,
			0,
			0,
			0,
			0,
			73,
			69,
			78,
			68,
			174,
			66,
			96,
			130,

		],
	})
	bytes = Xlsx.create_tables([
		{ name: "O'Brien East", table, drawings: [review, steps, preview] },
		{ name: "West", table, drawings: [Xlsx.chart({ kind: Lines, series: ["plan"] })] },
	])?
	Path.write_bytes!(Path.utf8("example.xlsx"), bytes)
}
