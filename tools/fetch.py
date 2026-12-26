import os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'musee/1.0'}
def get(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    d=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read(); open(p,'wb').write(d)
def api(a): return json.loads(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+a,headers=UA),timeout=60).read())
TEX="""marble_01 marble_tiles herringbone_parquet diagonal_parquet painted_plaster_wall red_plaster_weathered white_plaster_02 concrete_wall_008 smooth_concrete_floor hinoki_planks japanese_stone_wall asphalt_02 dark_wood black_walnut_veneer_01 oak_veneer_01 velour_velvet forest_leaves_02 snow_02 floor_tiles_06 square_tiled_wall white_bricks brown_leather book_pattern rock_wall_10 dirty_carpet floral_jacquard quatrefoil_jacquard_fabric terrazzo_tiles tatami_mat bamboo_wall white_stucco clay_plaster gravel_ground_01 stone_pathway metal_plate rusty_metal_sheet corrugated_iron wooden_panels dark_paneled_wood concrete_floor_02 white_sandstone_blocks_02 coast_sand_01 moon_02 slab_tiles mossy_cobblestone caban wood_floor_deck grey_plaster""".split()
MOD="""bronze_ray_statue bronze_shark_statue ceiling_fan coast_rocks_01 coast_rocks_05 fir_sapling modular_street_seating namaqualand_boulder_02 rock_moss_set_01 Chandelier_01 Chandelier_02 Chandelier_03 ArmChair_01 Sofa_01 sofa_02 sofa_03 mid_century_lounge_chair marble_bust_01 horse_statue_01 gothic_statue potted_plant_04 fern_02 street_lamp_01 wooden_lantern_01 exterior_aircon_unit Television_01 vintage_grandfather_clock_01 bronze_whale_statue lantern_chandelier_01 planter_box_01 Ottoman_01 painted_wooden_bench mantel_clock_01 side_table_01 desk_lamp_arm_01 calathea_orbifolia_01 vintage_suitcase GreenChair_01 potted_plant_02 pachira_aquatica_01 book_encyclopedia_set_01 decorative_book_set_01 modern_ceiling_lamp_01 plastic_crate_01 wooden_bookshelf_worn modular_electric_cables potted_plant_01""".split()
def tex(a):
    try:
        d=api(a)
        for k,n in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
            if k in d: get(d[k]['1k']['jpg']['url'],f'assets/tex/{a}_{n}.jpg')
    except Exception as e: print('TEX',a,e)
def mod(a):
    try:
        g=api(a)['gltf']['1k']['gltf']; b=f'assets/mod/{a}/'
        get(g['url'],b+a+'.gltf')
        for k,v in g['include'].items(): get(v['url'],b+k)
    except Exception as e: print('MOD',a,e)
def hdr(a,r='4k'):
    try: get(api(a)['hdri'][r]['hdr']['url'],f'assets/hdr/{a}.hdr')
    except Exception as e: print('HDR',a,e)
HDR="qwantani_dusk_2_puresky kloofendal_43d_clear_puresky belfast_sunset_puresky qwantani_night_puresky the_sky_is_on_fire moonlit_golf rogland_clear_night kloppenheim_02_puresky cloud_layers".split()
DEMO="ivy_beach_dunes witsand_beach blouberg_sunrise_1 venice_sunset piazza_san_marco little_paris_eiffel_tower snow_field passendorf_snow christmas_photo_studio_01 christmas_photo_studio_04 fouriesburg_mountain_cloudy champagne_castle_1 table_mountain_1 rosendal_park_sunset sunflowers sunny_rose_garden autumn_park simons_town_rocks small_harbor_01 cape_recife_beach shanghai_bund stadium_01 forest_grove dikhololo_sunset spree_bank teatro_massimo ingwe_beach_sunny golden_bay fireplace warm_restaurant_night winter_lake_01 harties st_peters_square_night quattro_canti lakeside_sunrise beach_parking".split()
with ThreadPoolExecutor(12) as ex:
    list(ex.map(tex,TEX)); list(ex.map(mod,MOD)); list(ex.map(lambda a:hdr(a,'4k'),HDR)); list(ex.map(lambda a:hdr(a,'2k'),DEMO))
