from sqlalchemy.orm import Session

from app.api.schemas import ProductCreate, ProductUpdate
from app.db.models import Product


def create_product(db: Session, product: ProductCreate):
    try:
        db_product = Product(**product.model_dump())
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product
    except Exception:
        db.rollback()
        raise


def get_product(db: Session, product_id: int):
    return db.query(Product).filter(Product.id == product_id).first()


def get_products(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Product).offset(skip).limit(limit).all()


def update_product(db: Session, db_product: Product, updates: ProductUpdate):
    try:
        for field, value in updates.model_dump(exclude_unset=True).items():
            setattr(db_product, field, value)

        db.commit()
        db.refresh(db_product)
        return db_product
    except Exception:
        db.rollback()
        raise


def delete_product(db: Session, db_product: Product):
    try:
        db.delete(db_product)
        db.commit()
    except Exception:
        db.rollback()
        raise
