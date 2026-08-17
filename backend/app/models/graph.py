import enum

from sqlalchemy import Boolean, Enum, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class NodeType(str, enum.Enum):
    building = "building"
    junction = "junction"


class GraphNode(Base):
    """A routable point on campus: a building entrance or a path junction."""

    __tablename__ = "graph_nodes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    node_type: Mapped[NodeType] = mapped_column(Enum(NodeType, native_enum=False))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    building_id: Mapped[int | None] = mapped_column(
        ForeignKey("buildings.id"), nullable=True, unique=True
    )

    building: Mapped["Building | None"] = relationship(back_populates="graph_node")
    edges_from: Mapped[list["GraphEdge"]] = relationship(
        foreign_keys="GraphEdge.from_node_id", back_populates="from_node"
    )
    edges_to: Mapped[list["GraphEdge"]] = relationship(
        foreign_keys="GraphEdge.to_node_id", back_populates="to_node"
    )


class GraphEdge(Base):
    """A walkable path segment between two nodes, with a real distance in meters."""

    __tablename__ = "graph_edges"

    id: Mapped[int] = mapped_column(primary_key=True)
    from_node_id: Mapped[int] = mapped_column(ForeignKey("graph_nodes.id"), index=True)
    to_node_id: Mapped[int] = mapped_column(ForeignKey("graph_nodes.id"), index=True)
    distance_meters: Mapped[float] = mapped_column(Float)
    bidirectional: Mapped[bool] = mapped_column(Boolean, default=True)

    from_node: Mapped["GraphNode"] = relationship(
        foreign_keys=[from_node_id], back_populates="edges_from"
    )
    to_node: Mapped["GraphNode"] = relationship(
        foreign_keys=[to_node_id], back_populates="edges_to"
    )
