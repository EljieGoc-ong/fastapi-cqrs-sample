# Mediator + CQRS Samples (Python FastAPI & .NET 8)

Two side-by-side implementations of mediator/CQRS/Onion/Vertical Slice: one in FastAPI, one in .NET 8 Minimal API with MediatR.

## Layout
- `python/` — FastAPI mediator/CQRS/onion/vertical-slice sample
- `dotnet/src/Orders.Api/` — .NET 8 minimal API with MediatR and the same Orders slice

## Quickstart
### Python (FastAPI)
```bash
cd python
python -m venv .venv && source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### .NET 8 (Minimal API + MediatR)
```bash
cd dotnet/src/Orders.Api
dotnet restore
dotnet run
```
- Swagger UI at http://localhost:5000/swagger (default Kestrel port).

## Feature: Orders
- Command: create an order; Query: fetch an order by id.
- Both samples use an in-memory repository and a mediator to dispatch handlers per vertical slice.

## Patterns used
- Mediator (MediatR style), CQRS, Onion layering, and Vertical Slice organization.

## More detail per stack
- Python: see `python/README.md`
- .NET 8: see `dotnet/README.md`

