from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import models, schemas
from app.database import get_db
from app.exceptions import CustomExceptionA, CustomExceptionB

router = APIRouter(prefix="/products", tags=["products"])

@router.post("/", response_model=schemas.ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    if product.price <= 0:
        raise CustomExceptionA("Product price must be greater than 0")
    
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@router.get("/{product_id}", response_model=schemas.ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if db_product is None:
        raise CustomExceptionB(f"Product with id {product_id} not found")
    return db_product

@router.get("/", response_model=List[schemas.ProductResponse])
def get_all_products(db: Session = Depends(get_db)):
    return db.query(models.Product).all()

@router.put("/{product_id}/description", response_model=schemas.ProductResponse)
def update_product_description(product_id: int, update_data: schemas.ProductUpdate, db: Session = Depends(get_db)):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if db_product is None:
        raise CustomExceptionB(f"Product with id {product_id} not found")
    
    db_product.description = update_data.description
    db.commit()
    db.refresh(db_product)
    return db_product