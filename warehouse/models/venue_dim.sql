CREATE TABLE analytics.venue_dim (
    venue_id        VARCHAR(32)  PRIMARY KEY,
    venue_name      VARCHAR(120) NOT NULL,
    city            VARCHAR(80)  NOT NULL,
    venue_capacity  INTEGER      NOT NULL
);
