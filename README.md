# Cyberdeck v0.6.4

Портативный терминал на базе ROCK Pi 4A с дисплеем Sharp Memory LCD 2,7″ (400 × 240), компактной клавиатурой и питанием от пауэрбанка. В печатном корпусе предусмотрены боковое окно для зарядки и выдвижной ящик для USB-адаптера Wi-Fi/Bluetooth.

Размер корпуса без кабеля — 126 × 145 мм, высота — 27–32 мм. Ручка ящика выступает на 2 мм слева.

![Рендер кибердеки v0.6.4 в собранном корпусе](assembly/closed.png)

[Описание конструкции и компонентов](docs/assembly.md)

## Печать и сборка

| Деталь | Файл |
| --- | --- |
| Основание корпуса | [base.stl](print/base.stl) |
| Лицевая рамка | [face.stl](print/face.stl) |
| Прижимная перегородка | [divider.stl](print/divider.stl) |
| Ящик для USB-адаптера | [dongle_drawer.stl](print/dongle_drawer.stl) |

## Исходники и 3D-сборка

- [Модель OpenSCAD](print/cyberdeck-v0.6.4.scad) — параметрический исходник корпуса. Чтобы экспортировать STL, задайте нужную деталь в параметре `part` (например, `base`), выполните рендер (F6) и выберите экспорт в STL.
- [Сборка GLB](assembly/cyberdeck-v0.6.4.glb) — модель, которую можно открыть в Blender и скрывать отдельные группы в Outliner.
- [Разнесённый вид](assembly/exploded.png) и [стойки дисплея](assembly/screen-supports.png) — рендеры для примерки деталей.
- [Скрипт Blender](assembly/build_scene.py) собирает GLB и рендеры из готовых STL и текстуры экрана. Из корня проекта запустите `blender --background --factory-startup --python-exit-code 1 --python assembly/build_scene.py`. Скрипт перезапишет GLB и три рендера в `assembly/`.
