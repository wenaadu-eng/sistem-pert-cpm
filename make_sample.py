import json
# (id, nama, predecessor, durasi CPM, a, m, b)
rows = [
("A","Survei lokasi dan pengukuran","",3,2,3,5),
("B","Desain gudang dan RAB","A",5,4,5,8),
("C","Pengurusan izin bangunan","A",6,4,6,10),
("D","Pengadaan material utama","B",4,3,4,7),
("E","Pembersihan dan perataan lahan","C",3,2,3,4),
("F","Pekerjaan pondasi","D,E",7,6,7,10),
("G","Struktur rangka baja dan kolom","F",10,8,10,14),
("H","Pemasangan atap","G",5,4,5,8),
("I","Pemasangan dinding","G",6,5,6,9),
("J","Pengecoran lantai gudang","G",5,4,5,7),
("K","Instalasi listrik dan penerangan","H,I",4,3,4,6),
("L","Instalasi drainase dan air","F",4,3,4,6),
("M","Pengadaan rak dan peralatan gudang","B",8,6,8,12),
("N","Finishing dan pengecatan","I,J,K",5,4,5,7),
("O","Pemasangan rak dan peralatan","L,M,N",3,2,3,5),
("P","Uji kelayakan dan serah terima","O",2,1,2,3),
]
acts=[dict(id=r[0],name=r[1],predecessors=[p for p in r[2].split(",") if p],
           duration=r[3],a=r[4],m=r[5],b=r[6]) for r in rows]
proj=dict(id="PRJ-001",name="Pembangunan Gudang Penyimpanan Hasil Pertanian",
 description="Pembangunan gudang penyimpanan hasil pertanian (jagung, kacang, dan hasil kebun) berukuran 12 x 24 m.",
 start_date="2026-12-01",target_date="2027-01-22",unit="hari")
json.dump(dict(project=proj,activities=acts),open("data/sample_project.json","w"),indent=2,ensure_ascii=False)
