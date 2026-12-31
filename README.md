# in-pals

Small 3D characters for the web, built from swappable parts. Bodies, heads, faces and accessories share one rig, so any head fits any body.

> Early work in progress. There is no published package yet, and the rig may still change.

![Cyberkemono cat: front, side and back](docs/cyberkemono/recipe/sheet-now.webp)

## Try it

```sh
npm install
npm run dev
```

Then open http://localhost:5199. It shows the parts in `registry/`.

## What is here

| Path | Contents |
| --- | --- |
| `registry/` | Bodies, heads, faces and accessories (glTF), plus a React Three Fiber component |
| `docs/rig.md` | The rig: 18 bones, sockets, sizes and material names (Japanese) |
| `docs/cyberkemono/` | The Cyberkemono animals: spec, source images and the full recipe (Japanese) |
| `scripts/` | Build, compress and validate parts |
| `AGENTS.md` | Working rules for AI agents (Japanese) |

`npm run validate` checks every part in the registry.

## Cyberkemono: twelve animals

![The twelve animals, each in four palettes](docs/cyberkemono/recipe/animals-palettes.webp)

![The four new gear sets on the cat. In each pair, the reference is on top and the 3D model below](docs/cyberkemono/recipe/gear-sets.webp)

An experiment, not in the registry yet. Cat, fox, dog, rabbit, bear, mouse, sheep, deer, dragon, lion, pig and monkey share one body; only the heads differ. Five gear sets (standard, seraph, siege, oni and retro) fit the same six sockets, so any animal can wear any set. Their shape is code: `scripts/blender/cyber_cat.py` builds the body, the cat head and six pieces of gear in Blender 5.3, and `cyber_animals.py` holds the measurements of the other eleven heads. `cyber_gear.py` builds the other four gear sets, and `demo/cyber/gear-sets.js` lists the parts and colors of each set. [recipe.md](docs/cyberkemono/recipe/recipe.md) lists every measurement and command. Colors live in one table and change at runtime, with no extra models or textures: see [PALETTE.md](docs/cyberkemono/PALETTE.md). `npm run cyber` rebuilds everything, checks it against the spec and compares it with the reference images (Blender 5.3 and Edge required). The reference images in `assets/source/` were made with an image generation AI.

## License

- Code: [MIT](LICENSE)
- 3D models, textures and images: [CC0 1.0](LICENSE-ASSETS). No credit needed.

The skeleton and the motions are adapted from [KayKit Character Pack: Adventurers](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0) by Kay Lousberg (CC0). See [third_party/kaykit](third_party/kaykit/README.md).
