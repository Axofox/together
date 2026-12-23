-- The tailor, Bobbin & Brass, stands at the end of the east path (TAILOR in site/plots.js). Trees on its plot are not drawn, so they don't count.
-- The same list as in 20261222200000_roomier_landing.sql, with one more plot.
create or replace function public._shop_plots() returns table (x float8, y float8, yaw float8, x0 float8, y0 float8, x1 float8, y1 float8)
language sql immutable set search_path = public as $$
  values (-151.6::float8, 5.8::float8, 0::float8, -6.6::float8, -7.2::float8, 9.2::float8, 3.6::float8),   -- tavern
    (-159.7, -13.35, pi() / 2, -7, -5.3, 7, 4.4),   -- greenhouse
    (-151.4, -23.95, pi() / 2, -6.2, -5, 6.2, 4.6),   -- wood workshop
    (-140.4, -21.88, -pi() / 2, -5.6, -5, 6, 4.4),   -- tool shop
    (-127.8, -16.4, pi(), -5.9, -5.2, 8, 4.4),   -- robot store
    (-126.65, -5.3, 0, -6.3, -5, 8.1, 4.4),   -- tailor
    (-145.8, -10.9, 0, -5.5, -5.5, 5.5, 5.5),   -- square
    (-145.8, -10.9, 0, -5.5, 3.5, -0.5, 11.5),   -- path north to the tavern
    (-145.8, -10.9, 0, -11.5, -2.5, -3.5, 2.5),   -- path west to the greenhouse
    (-145.8, -10.9, 0, -2.5, -23.5, 2.5, -3.5),   -- path south
    (-145.8, -10.9, 0, 3.5, -2.5, 23.5, 2.5),   -- path east
    (-75, -3.5, 0, -2.8, -19.6, 2.8, -15.2) $$;   -- shore end of the fishing hut's bridge
