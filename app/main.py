from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config.settings import settings
from app.config.database import engine, Base
import app.models.models  # noqa

from app.controllers.auth_controller              import router as auth_router
from app.controllers.paciente_controller          import router as paciente_router
from app.controllers.medico_controller            import router as medico_router
from app.controllers.funcionario_controller       import router as funcionario_router
from app.controllers.consulta_controller          import router as consulta_router
from app.controllers.agenda_controller            import router as agenda_router
from app.controllers.teleconsulta_controller      import router as teleconsulta_router
from app.controllers.prontuario_controller        import router as prontuario_router
from app.controllers.prontuario_paciente_controller import router as pront_pac_router
from app.controllers.prescricao_controller        import router as prescricao_router
from app.controllers.exame_controller             import router as exame_router
from app.controllers.internacao_controller        import router_internacoes, router_leitos
from app.controllers.admin_controller             import router_suprimentos, router_auditoria
from app.controllers.usuario_controller           import router as usuario_router


def create_app() -> FastAPI:
    Base.metadata.create_all(bind=engine)

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Sistema de Gestão Hospitalar e de Serviços de Saúde — VidaPlus",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(status_code=exc.status_code, content={"sistema_vidaplus_diz": exc.detail})

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"], allow_credentials=True,
        allow_methods=["*"], allow_headers=["*"],
    )

    prefix = "/vidaplus"
    for r in [auth_router, paciente_router, medico_router, funcionario_router,
              consulta_router, agenda_router, teleconsulta_router,
              prontuario_router, pront_pac_router, prescricao_router,
              exame_router, router_internacoes, router_leitos,
              router_suprimentos, router_auditoria, usuario_router]:
        app.include_router(r, prefix=prefix)

    @app.get("/", tags=["Status"])
    def root():
        return {
            "sistema": settings.APP_NAME,
            "versao":  settings.APP_VERSION,
            "status":  "online",
            "api":     "/vidaplus",
        }

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.PORT, reload=True)