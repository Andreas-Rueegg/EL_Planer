-- SGK Library CRM extension (project stakeholders + CH postal reference)
-- Date: 2026-03-02

CREATE TABLE IF NOT EXISTS `sgk_crm_address` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `usage_type` VARCHAR(32) NULL,
  `line1` VARCHAR(255) NULL,
  `line2` VARCHAR(255) NULL,
  `postal_code` VARCHAR(16) NULL,
  `locality` VARCHAR(128) NULL,
  `canton` VARCHAR(16) NULL,
  `country_code` VARCHAR(2) NOT NULL DEFAULT 'CH',
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_addr_postal_locality` (`postal_code`, `locality`),
  KEY `idx_addr_locality` (`locality`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `sgk_crm_organization` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(191) NOT NULL,
  `address_id` BIGINT UNSIGNED NULL,
  `email` VARCHAR(255) NULL,
  `phone` VARCHAR(64) NULL,
  `website` VARCHAR(255) NULL,
  `note` TEXT NULL,
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_org_name` (`name`),
  KEY `idx_org_address` (`address_id`),
  CONSTRAINT `fk_org_address` FOREIGN KEY (`address_id`)
    REFERENCES `sgk_crm_address`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `sgk_crm_person` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `first_name` VARCHAR(128) NULL,
  `last_name` VARCHAR(128) NOT NULL,
  `function_title` VARCHAR(128) NULL,
  `address_id` BIGINT UNSIGNED NULL,
  `org_id` BIGINT UNSIGNED NULL,
  `email` VARCHAR(255) NULL,
  `phone` VARCHAR(64) NULL,
  `note` TEXT NULL,
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_person_last_name` (`last_name`),
  KEY `idx_person_address` (`address_id`),
  KEY `idx_person_org` (`org_id`),
  CONSTRAINT `fk_person_address` FOREIGN KEY (`address_id`)
    REFERENCES `sgk_crm_address`(`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_person_org` FOREIGN KEY (`org_id`)
    REFERENCES `sgk_crm_organization`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `sgk_crm_project_role` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `project_id` BIGINT UNSIGNED NOT NULL,
  `role_code` VARCHAR(32) NOT NULL,
  `organization_id` BIGINT UNSIGNED NULL,
  `person_id` BIGINT UNSIGNED NULL,
  `address_id` BIGINT UNSIGNED NULL,
  `note` TEXT NULL,
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_project_role` (`project_id`, `role_code`),
  KEY `idx_prj_role_project` (`project_id`),
  KEY `idx_prj_role_org` (`organization_id`),
  KEY `idx_prj_role_person` (`person_id`),
  KEY `idx_prj_role_address` (`address_id`),
  CONSTRAINT `fk_prj_role_org` FOREIGN KEY (`organization_id`)
    REFERENCES `sgk_crm_organization`(`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_prj_role_person` FOREIGN KEY (`person_id`)
    REFERENCES `sgk_crm_person`(`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_prj_role_address` FOREIGN KEY (`address_id`)
    REFERENCES `sgk_crm_address`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `sgk_ref_ch_postal` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `postal_code` VARCHAR(16) NOT NULL,
  `locality` VARCHAR(128) NOT NULL,
  `canton` VARCHAR(16) NULL,
  `country_code` VARCHAR(2) NOT NULL DEFAULT 'CH',
  `bfs_number` INT NULL,
  `latitude` DECIMAL(10,7) NULL,
  `longitude` DECIMAL(10,7) NULL,
  `source` VARCHAR(64) NULL,
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_postal_locality_country` (`postal_code`, `locality`, `country_code`),
  KEY `idx_postal_code` (`postal_code`),
  KEY `idx_locality` (`locality`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Optional additional project columns (adjust table name if needed)
ALTER TABLE `project` ADD COLUMN IF NOT EXISTS `postal_code` VARCHAR(16) NULL;
ALTER TABLE `project` ADD COLUMN IF NOT EXISTS `city` VARCHAR(128) NULL;
ALTER TABLE `project` ADD COLUMN IF NOT EXISTS `canton` VARCHAR(16) NULL;
ALTER TABLE `project` ADD COLUMN IF NOT EXISTS `country_code` VARCHAR(2) NULL DEFAULT 'CH';
ALTER TABLE `project` ADD COLUMN IF NOT EXISTS `building_no` VARCHAR(64) NULL;
ALTER TABLE `project` ADD COLUMN IF NOT EXISTS `parcel_no` VARCHAR(128) NULL;
