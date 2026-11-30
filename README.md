# Cyberdeck v0.7-alpha.1

Портативный терминал на базе ROCK Pi 4A с дисплеем Sharp Memory LCD 2,7″ (400 × 240), компактной клавиатурой и питанием от пауэрбанка. Справа в печатном корпусе предусмотрены отдельные окна для USB-C и кнопки пауэрбанка, слева — выдвижной ящик для USB-адаптера Wi-Fi/Bluetooth.

Размер корпуса без кабеля — 126 × 145 мм, высота — 27–32 мм. Ручка ящика выступает на 2 мм слева.

![Рендер кибердеки v0.7-alpha.1 в собранном корпусе](assembly/closed.png)

[Описание конструкции и компонентов](docs/assembly.md)

## Печать и сборка

| Деталь | Файл |
| --- | --- |
| Основание корпуса | [base.stl](print/base.stl) |
| Лицевая рамка | [face.stl](print/face.stl) |
| Прижимная перегородка | [divider.stl](print/divider.stl) |
| Ящик для USB-адаптера | [dongle_drawer.stl](print/dongle_drawer.stl) |

## Исходники и 3D-сборка

- [Модель OpenSCAD](print/cyberdeck-v0.7-alpha.1.scad) — параметрический исходник корпуса. Чтобы экспортировать STL, задайте нужную деталь в параметре `part` (например, `base`), выполните рендер (F6) и выберите экспорт в STL.
- [Сборка GLB](assembly/cyberdeck-v0.7-alpha.1.glb) показывает рабочую укладку кабеля. В Blender отдельные группы можно скрывать в Outliner.
- На [сборке в положении зарядки](assembly/charging-access.glb) и [виде правой стороны крупным планом](assembly/charging-detail.png) показан кабель питания с отведённым штекером.
- [Разнесённый вид](assembly/exploded.png) показывает расположение деталей, [вид стоек дисплея](assembly/screen-supports.png) — внутреннюю сторону рамки.
- [Скрипт Blender](assembly/build_scene.py) собирает GLB и рендеры из готовых STL и текстуры экрана. Из корня проекта запустите `blender --background --factory-startup --python-exit-code 1 --python assembly/build_scene.py`. Скрипт перезапишет две сборки GLB и четыре рендера в `assembly/`.
