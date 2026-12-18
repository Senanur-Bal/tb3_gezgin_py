<div align="center">

# 🤖 Haritada Beş Noktaya Gezinme
### ROS 2 Humble | TurtleBot3 Burger | Nav2 | Python
**`tb3_gezgin_py`**

SLAM ile çıkarılan `turtlebot3_world` haritası üzerinde **TurtleBot3 Burger** robotunun `nav2_simple_commander` (`BasicNavigator`) aracılığıyla beş hedef noktaya sırasıyla otonom ulaşmasını sağlayan ROS 2 Python paketi.

</div>

---

## 📌 Proje Hakkında

Bu proje kapsamında TurtleBot3 Burger robotunun `turtlebot3_world` (altıgen duvarlı, sütunlu) simülasyon dünyasının haritası SLAM ile oluşturulmuş ve `maps/` dizinine kaydedilmiştir. Geliştirilen `tb3_gezgin_py` paketi, hedef koordinatlarını `config/waypoints.yaml` dosyasından okur. ROS 2 Humble `rcl` YAML ayrıştırıcı kısıtına takılmamak için düz liste/anahtar yapısıyla (`wp1`–`wp5`) yükler ve her bir hedefe ulaşma sonucunu (`SUCCEEDED` / `CANCELED` / `ABORTED`) terminal ekranına yazdırır.

## 🎯 Projenin Amaçları

- SLAM ile oluşturulan haritayı (`map.pgm` / `map.yaml`) Nav2 ile kullanmak.
- `rclpy`, `geometry_msgs` ve `nav2_simple_commander` bağımlılıklarıyla `tb3_gezgin_py` paketini oluşturmak.
- Beş hedef noktayı (`wp1`–`wp5`) `config/waypoints.yaml` parametre dosyasından okumak.
- Robotun beş noktaya sırasıyla otonom gitmesini sağlamak.
- Bonus kapsamında her noktanın varış sonucunu terminal ekranına yazdırmak.

## 🛠️ Kullanılan Teknolojiler

| Teknoloji | Açıklama |
|---|---|
| Ubuntu 22.04 | İşletim sistemi |
| ROS 2 Humble | Robotik yazılım altyapısı |
| Python | Paket ve düğüm geliştirme |
| TurtleBot3 Burger | Mobil robot simülasyonu |
| SLAM & Nav2 | Haritalandırma ve otonom navigasyon |
| `rclpy` | ROS 2 Python istemcisi |
| `nav2_simple_commander` | `BasicNavigator` ile hedef takibi |
| YAML | `config/waypoints.yaml` parametre yönetimi |

## 📁 Proje Klasör Yapısı

```text
ros2_ws/src/tb3_gezgin_py/
├── config/
│   └── waypoints.yaml
├── maps/
│   ├── map.pgm
│   ├── map.yaml
│   ├── harita_kayit.pgm
│   └── harita_kayit.yaml
├── pictures/
│   ├── terminal.jpeg
│   ├── RViz2.jpeg
│   ├── robot.jpeg
│   └── hareket.jpeg
├── tb3_gezgin_py/
│   ├── __init__.py
│   └── gezgin_node.py
├── .gitignore
├── package.xml
├── setup.cfg
├── setup.py
└── README.md
```

> `map.pgm` / `map.yaml` ödevde istenen teslim dosyalarıdır. `harita_kayit.*` aynı haritanın paket içi kopyasıdır ve Nav2 bu kopya ile başlatılır.

## 🗺️ 1. Haritanın Oluşturulması ve Kaydedilmesi

`turtlebot3_world` dünyasının haritası SLAM ile çıkarıldıktan sonra `~/map` olarak kaydedilir ve paket içindeki `maps/` klasörüne kopyalanır:

```bash
source /opt/ros/humble/setup.bash
ros2 run nav2_map_server map_saver_cli -f ~/map
cp ~/map.pgm ~/map.yaml ~/ros2_ws/src/tb3_gezgin_py/maps/
```

## ⚙️ 2. Hedef Koordinatları (`config/waypoints.yaml`)

Altıgen haritadaki sütunların şişirme (inflation) alanlarına takılmadan güvenli geçiş sağlamak için beş nokta aşağıdaki gibi tanımlanmıştır. Her nokta `[x, y, yaw]` biçimindedir (x, y metre; yaw radyan):

```yaml
gezgin_node:
  ros__parameters:
    wp1: [0.15, 0.00, 0.00]
    wp2: [0.15, 0.15, 1.57]
    wp3: [-0.15, 0.15, 3.14]
    wp4: [-0.15, -0.15, -1.57]
    wp5: [0.00, 0.00, 0.00]
```

## 📦 3. Derleme ve Kurulum

```bash
cd ~/ros2_ws
rm -rf install/tb3_gezgin_py/share/tb3_gezgin_py/config   # eski config kopyasını temizler
source /opt/ros/humble/setup.bash
colcon build --packages-select tb3_gezgin_py --symlink-install
source ~/ros2_ws/install/setup.bash
ros2 pkg list | grep tb3_gezgin_py
```

> `rm -rf` satırı, daha önce oluşmuş eski `config` kopyasının yeni dosyayı gölgelemesini önlemek içindir.

## 📍 4. Nav2 ve Gezinme Düğümünü Çalıştırma

Her adım ayrı bir terminalde çalıştırılır.

**1. Gazebo simülasyonu:** `turtlebot3_world` dünyasını başlatın.

```bash
source /opt/ros/humble/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

**2. Nav2 + RViz2:** `use_sim_time:=True` ve kaydedilen harita ile başlatın.

```bash
source /opt/ros/humble/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_navigation2 navigation2.launch.py \
  use_sim_time:=True \
  map:=$HOME/ros2_ws/src/tb3_gezgin_py/maps/harita_kayit.yaml
```

RViz2 açıldığında **2D Pose Estimate** aracıyla robotun başlangıç konumunu ve yönünü haritayla hizalayın.

**3. Gezinme düğümü:**

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 run tb3_gezgin_py gezgin --ros-args \
  --params-file ~/ros2_ws/install/tb3_gezgin_py/share/tb3_gezgin_py/config/waypoints.yaml
```

## ⭐ 5. Bonus Özelliği — Test Sonuçları

Düğüm, her hedefe varış sonucunu terminale yazdırır:

- [1/5] (0.15, 0.00, yaw=0.00) → Basarili (SUCCEEDED)
- [2/5] (0.15, 0.15, yaw=1.57) → Basarili (SUCCEEDED)
- [3/5] (-0.15, 0.15, yaw=3.14) → Basarili (SUCCEEDED)
- [4/5] (-0.15, -0.15, yaw=-1.57) → Basarili (SUCCEEDED)
- [5/5] (0.00, 0.00, yaw=0.00) → Basarili (SUCCEEDED)

## 🖥️ 6. Proje Ekran Görüntüleri

| Görünüm | Ekran Görüntüsü |
|---|---|
| Terminal Çıktısı (5/5 SUCCEEDED) | ![Terminal](pictures/terminal.jpeg) |
| RViz2 Harita ve Costmap | ![RViz2](pictures/RViz2.jpeg) |
| Gazebo Robot Görünümü | ![Robot](pictures/robot.jpeg) |
| Hareket Anı (RViz2 + Gazebo) | ![Hareket](pictures/hareket.jpeg) |

## 📤 7. GitHub Teslimi

GitHub'da **README eklemeden** Public bir `tb3_gezgin_py` deposu oluşturduktan sonra:

```bash
git config --global user.name "Senanur Bal"
git config --global user.email "E-POSTA_ADRESINIZ"

cd ~/ros2_ws/src/tb3_gezgin_py
cp ~/map.pgm ~/map.yaml maps/
echo "__pycache__/" > .gitignore
git init
git add .
git commit -m "Ödev: TurtleBot3 beş nokta"
git branch -M main
git remote add origin https://github.com/Senanur-Bal/tb3_gezgin_py.git
git push -u origin main
```

> `git push` sırasında parola yerine **Personal Access Token** girilmelidir.
