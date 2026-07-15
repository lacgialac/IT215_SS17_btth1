from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    Table,
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


# ------------------------------------------------------------------
# Bảng trung gian (Association Table) cho quan hệ N-N: Package <-> Truck
# Không tạo class riêng vì bảng này không cần thuộc tính nghiệp vụ nào khác
# ngoài 2 khóa ngoại, và không được truy vấn trực tiếp như một thực thể độc lập.
# ------------------------------------------------------------------
package_truck = Table(
    "package_truck",
    Base.metadata,
    Column("package_id", Integer, ForeignKey("packages.id"), primary_key=True),
    Column("truck_id", Integer, ForeignKey("trucks.id"), primary_key=True),
)


# ------------------------------------------------------------------
# Thực thể 1: Warehouse (Nhà kho)
# Quan hệ 1-N: Một Warehouse -> Nhiều Package
# Khóa ngoại đặt ở bảng "Nhiều" (Package), Warehouse không giữ FK.
# ------------------------------------------------------------------
class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True, index=True)
    warehouse_name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)

    # Phía "1" của quan hệ 1-N -> trả về danh sách Package
    packages = relationship(
        "Package",
        back_populates="warehouse",
    )


# ------------------------------------------------------------------
# Thực thể 2: Package (Kiện hàng)
# - Quan hệ N-1 với Warehouse (FK: warehouse_id)
# - Quan hệ 1-1 với Waybill (FK unique nằm bên Waybill, không nằm ở đây)
# - Quan hệ N-N với Truck (qua bảng trung gian package_truck)
# ------------------------------------------------------------------
class Package(Base):
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True)
    package_code = Column(String(100), unique=True, nullable=False, index=True)
    weight = Column(Float, nullable=False)

    # FK của quan hệ 1-N: đặt ở bảng phía "Nhiều" (Package)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)

    # Phía "Nhiều" của quan hệ 1-N -> trỏ ngược về 1 Warehouse
    warehouse = relationship(
        "Warehouse",
        back_populates="packages",
    )

    # Quan hệ 1-1 với Waybill: FK unique nằm bên bảng Waybill (bảng phụ),
    # nên phía Package chỉ khai báo relationship trỏ sang, không có FK ở đây.
    # uselist=False để SQLAlchemy hiểu đây là quan hệ 1-1 (trả về 1 object, không phải list)
    waybill = relationship(
        "Waybill",
        back_populates="package",
        uselist=False,
    )

    # Quan hệ N-N với Truck, bắt buộc dùng secondary trỏ về bảng trung gian
    trucks = relationship(
        "Truck",
        secondary=package_truck,
        back_populates="packages",
    )


# ------------------------------------------------------------------
# Thực thể 3: Waybill (Vận đơn chi tiết)
# Quan hệ 1-1 với Package.
# FK package_id đặt ở đây (bảng phụ) và bắt buộc unique=True
# để đảm bảo mỗi Package chỉ có duy nhất 1 Waybill.
# ------------------------------------------------------------------
class Waybill(Base):
    __tablename__ = "waybills"

    id = Column(Integer, primary_key=True, index=True)
    tracking_number = Column(String(100), nullable=False)
    shipping_status = Column(String(50), nullable=False)

    # FK của quan hệ 1-1: unique=True là điều kiện bắt buộc
    # để ràng buộc "1 Package chỉ có 1 Waybill" ở tầng database.
    package_id = Column(Integer, ForeignKey("packages.id"), unique=True, nullable=False)

    package = relationship(
        "Package",
        back_populates="waybill",
    )


# ------------------------------------------------------------------
# Thực thể 4: Truck (Xe tải vận chuyển)
# Quan hệ N-N với Package (qua bảng trung gian package_truck)
# ------------------------------------------------------------------
class Truck(Base):
    __tablename__ = "trucks"

    id = Column(Integer, primary_key=True, index=True)
    license_plate = Column(String(20), nullable=False)

    packages = relationship(
        "Package",
        secondary=package_truck,
        back_populates="trucks",
    )