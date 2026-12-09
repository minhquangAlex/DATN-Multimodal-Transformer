"""Hai ngôn ngữ cho demo. Bản dịch chỉ dùng để hiển thị; mô hình vẫn đọc dữ liệu gốc tiếng Anh."""
import json
from pathlib import Path

import streamlit as st

DESCRIPTIONS = json.loads(Path(__file__).with_name('descriptions_vi.json').read_text(encoding='utf-8'))


def vi():
    return st.session_state.get('lang') != 'en'


def tr(vietnamese, english):
    return vietnamese if vi() else english


def _pairs(text):
    return dict(item.split('=') for item in text.split('|'))


GROUPS = _pairs(
    'Garment Upper body=Trang phục thân trên|Garment Lower body=Trang phục thân dưới|Garment Full body=Trang phục toàn thân|'
    'Accessories=Phụ kiện|Underwear=Đồ lót|Shoes=Giày dép|Swimwear=Đồ bơi|Socks & Tights=Tất và quần tất|Nightwear=Đồ ngủ|'
    'Unknown=Chưa phân loại|Bags=Túi xách|Items=Vật dụng khác|Cosmetic=Mỹ phẩm|Garment and Shoe care=Chăm sóc quần áo, giày')

TYPES = _pairs(
    'Trousers=Quần dài|Dress=Váy liền|Sweater=Áo len|T-shirt=Áo thun|Blouse=Áo kiểu|Top=Áo|Shorts=Quần short|Shirt=Áo sơ mi|'
    'Underwear bottom=Quần lót|Vest top=Áo ba lỗ|Jacket=Áo khoác|Bra=Áo ngực|Skirt=Chân váy|Hoodie=Áo hoodie|'
    'Swimwear bottom=Quần bơi|Leggings/Tights=Quần legging|Socks=Tất|Bikini top=Áo bikini|Bag=Túi|Cardigan=Áo cardigan|'
    'Blazer=Áo blazer|Scarf=Khăn quàng|Earring=Bông tai|Boots=Bốt|Sneakers=Giày thể thao|Other accessories=Phụ kiện khác|'
    'Jumpsuit/Playsuit=Đồ liền thân|Hat/beanie=Mũ len|Pyjama set=Bộ pyjama|Sunglasses=Kính râm|Hair/alice band=Băng đô|'
    'Bodysuit=Bodysuit|Necklace=Dây chuyền|Swimsuit=Đồ bơi liền|Underwear Tights=Quần tất|Coat=Áo măng tô|Sandals=Sandal|'
    'Belt=Thắt lưng|Polo shirt=Áo polo|Ring=Nhẫn|Cap/peaked=Mũ lưỡi trai|Underwear body=Bodysuit lót|Garment Set=Bộ đồ|'
    'Gloves=Găng tay|Flat shoe=Giày bệt|Other shoe=Giày khác|Pyjama bottom=Quần pyjama|Ballerinas=Giày búp bê|'
    'Heeled sandals=Sandal cao gót|Hair string=Dây cột tóc|Dungarees=Quần yếm|Night gown=Váy ngủ|Wedge=Giày đế xuồng|'
    'Hair clip=Kẹp tóc|Pumps=Giày cao gót|Hat/brim=Mũ rộng vành|Outdoor Waistcoat=Áo gile ngoài trời|Watch=Đồng hồ|'
    'Swimwear set=Bộ đồ bơi|Flip flop=Dép xỏ ngón|Kids Underwear top=Áo lót trẻ em|Pyjama jumpsuit/playsuit=Đồ ngủ liền thân|'
    'Bracelet=Vòng tay|Tailored Waistcoat=Áo gile may đo|Outdoor trousers=Quần ngoài trời|Unknown=Chưa phân loại|'
    'Slippers=Dép đi trong nhà|Nipple covers=Miếng dán ngực|Robe=Áo choàng|Bootie=Bốt ngắn|Tie=Cà vạt|'
    'Underwear set=Bộ đồ lót|Sarong=Khăn sarong|Dog Wear=Đồ cho chó|Wallet=Ví|Umbrella=Ô|Heels=Giày gót|'
    'Long John=Quần giữ nhiệt|Underdress=Váy lót|Hair ties=Dây buộc tóc|Fine cosmetics=Mỹ phẩm cao cấp|'
    'Outdoor overall=Đồ liền ngoài trời|Soft Toys=Thú bông|Costumes=Đồ hóa trang|Straw hat=Mũ cói|'
    'Bra extender=Móc nối áo ngực|Hairband=Băng đô|Weekend/Gym bag=Túi du lịch, tập gym|Tote bag=Túi tote|'
    'Waterbottle=Bình nước|Beanie=Mũ len|Earrings=Bông tai|Shoulder bag=Túi đeo vai|Sewing kit=Bộ kim chỉ')

COLOURS = _pairs(
    'Black=Đen|White=Trắng|Dark Blue=Xanh dương đậm|Grey=Xám|Light Pink=Hồng nhạt|Light Beige=Be nhạt|Blue=Xanh dương|'
    'Dark Red=Đỏ đậm|Beige=Be|Red=Đỏ|Off White=Trắng ngà|Light Blue=Xanh dương nhạt|Dark Grey=Xám đậm|'
    'Greenish Khaki=Kaki ánh xanh|Light Grey=Xám nhạt|Dark Green=Xanh lá đậm|Yellow=Vàng|Light Orange=Cam nhạt|'
    'Yellowish Brown=Nâu vàng|Pink=Hồng|Gold=Vàng kim|Dark Pink=Hồng đậm|Dark Beige=Be đậm|Dark Orange=Cam đậm|'
    'Orange=Cam|Silver=Bạc|Dark Turquoise=Xanh ngọc đậm|Light Yellow=Vàng nhạt|Dark Yellow=Vàng đậm|Green=Xanh lá|'
    'Light Turquoise=Xanh ngọc nhạt|Light Green=Xanh lá nhạt|Other Pink=Hồng khác|Dark Purple=Tím đậm|'
    'Greyish Beige=Be xám|Turquoise=Xanh ngọc|Other Red=Đỏ khác|Light Red=Đỏ nhạt|Other Yellow=Vàng khác|Purple=Tím|'
    'Light Purple=Tím nhạt|Other=Màu khác|Other Blue=Xanh khác|Bronze/Copper=Đồng|Other Orange=Cam khác|'
    'Unknown=Không rõ màu|Other Purple=Tím khác|Transparent=Trong suốt|Other Green=Xanh lá khác')

LINES = _pairs('Ladieswear=Thời trang nữ|Divided=Dòng trẻ Divided|Baby/Children=Trẻ em|Menswear=Thời trang nam|Sport=Thể thao')


def name(mapping, value):
    return mapping.get(value, value) if vi() else value
