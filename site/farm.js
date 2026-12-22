// The farmer's house, Cluck & Cog: a mechanical hen on her nest (model: tools/farm.py), on the meadow between the landing and the lake.
// Its own metres: front at -y, she looks to -x. The front faces the way from the landing to the fishing hut.
export const FARM = {
  x: -108, y: -2.5, yaw: 0, fp: [-5.4, -5.2, 5.6, 3.3], margin: 1, model: 'farm', name: 'Cluck & Cog',
  // the parts that block walking
  solid: [[-2.5, -1.9, 2.4, 1.9], [-1.1, -3.0, 0.2, -2.2], [0.6, -3.2, 2.2, -2.3],      // the hen on her nest, porch, window with the crates below
    [-1.5, -3.5, -1.5, -3.5], [2.7, -3.0, 2.7, -3.0], [-4.6, -3.2, -2.1, -3.2],          // posts under the wing, name board
    [-4.6, -0.7, -4.5, 0.7], [3.2, -1.0, 4.9, -1.0], [3.9, 0.7, 4.0, 2.4], [-2.1, -3.7, -1.6, -3.4]],   // straw bales, chute and egg box, boiler, pumpkins
};
