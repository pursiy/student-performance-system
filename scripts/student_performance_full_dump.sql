    -- MySQL dump 10.13  Distrib 8.4.9, for Win64 (x86_64)
--
-- Host: localhost    Database: student_performance
-- ------------------------------------------------------
-- Server version	8.4.9

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `student_performance`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `student_performance` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `student_performance`;

--
-- Table structure for table `disciplines`
--

DROP TABLE IF EXISTS `disciplines`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `disciplines` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `teacher` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `credits` tinyint NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  CONSTRAINT `chk_disciplines_credits` CHECK ((`credits` between 1 and 10))
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `disciplines`
--

LOCK TABLES `disciplines` WRITE;
/*!40000 ALTER TABLE `disciplines` DISABLE KEYS */;
INSERT INTO `disciplines` VALUES (1,'Основы программирования на Python','Ткачев Павел Сергеевич',4),(2,'Базы данных и SQL','Морозова Анна Викторовна',3),(3,'Веб-технологии','Соколов Дмитрий Ильич',3),(4,'Объектно-ориентированное программирование','Кузнецова Елена Анатольевна',4),(5,'Информационные системы','Лебедев Михаил Николаевич',3),(6,'Математические основы информатики','Орлова Наталья Владимировна',4),(7,'Компьютерные сети','Федоров Алексей Андреевич',3),(8,'Проектирование пользовательских интерфейсов','Белова Ирина Сергеевна',3);
/*!40000 ALTER TABLE `disciplines` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `grades`
--

DROP TABLE IF EXISTS `grades`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `grades` (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int NOT NULL,
  `discipline_id` int NOT NULL,
  `value` tinyint NOT NULL,
  `date` date NOT NULL,
  `comment` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_grades_student` (`student_id`),
  KEY `idx_grades_discipline` (`discipline_id`),
  KEY `idx_grades_date` (`date`),
  CONSTRAINT `fk_grades_discipline` FOREIGN KEY (`discipline_id`) REFERENCES `disciplines` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_grades_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `chk_grades_value` CHECK ((`value` between 2 and 5))
) ENGINE=InnoDB AUTO_INCREMENT=106 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `grades`
--

LOCK TABLES `grades` WRITE;
/*!40000 ALTER TABLE `grades` DISABLE KEYS */;
INSERT INTO `grades` VALUES (1,1,2,4,'2026-09-10','','2026-12-18 13:45:10'),(2,1,3,5,'2026-09-24','','2026-12-18 13:45:10'),(3,1,5,4,'2026-11-15','Задание выполнено с незначительными замечаниями.','2026-12-18 13:45:10'),(4,1,7,5,'2026-09-18','Лабораторная работа защищена.','2026-12-18 13:45:10'),(5,1,6,4,'2026-11-29','','2026-12-18 13:45:10'),(6,1,4,4,'2026-11-03','','2026-12-18 13:45:10'),(7,2,2,3,'2026-09-07','','2026-12-18 13:45:10'),(8,2,3,5,'2026-10-31','Практическое задание выполнено полностью.','2026-12-18 13:45:10'),(9,2,5,5,'2026-10-20','Задание выполнено с незначительными замечаниями.','2026-12-18 13:45:10'),(10,2,7,5,'2026-10-21','','2026-12-18 13:45:10'),(11,2,6,3,'2026-11-04','','2026-12-18 13:45:10'),(12,2,4,2,'2026-10-25','Ответ на семинаре.','2026-12-18 13:45:10'),(13,2,1,3,'2026-11-25','','2026-12-18 13:45:10'),(14,9,2,4,'2026-10-01','','2026-12-18 13:45:10'),(15,9,3,5,'2026-10-06','','2026-12-18 13:45:10'),(16,9,5,2,'2026-10-06','','2026-12-18 13:45:10'),(17,9,7,4,'2026-11-04','','2026-12-18 13:45:10'),(18,9,6,4,'2026-10-24','Ответ на семинаре.','2026-12-18 13:45:10'),(19,9,4,4,'2026-12-03','','2026-12-18 13:45:10'),(20,9,1,4,'2026-09-28','','2026-12-18 13:45:10'),(21,9,8,5,'2026-11-05','Требуется доработка решения.','2026-12-18 13:45:10'),(22,3,2,4,'2026-09-14','Лабораторная работа защищена.','2026-12-18 13:45:10'),(23,3,3,3,'2026-10-28','Требуется доработка решения.','2026-12-18 13:45:10'),(24,3,5,3,'2026-11-18','','2026-12-18 13:45:10'),(25,3,7,5,'2026-11-29','','2026-12-18 13:45:10'),(26,3,6,3,'2026-11-28','','2026-12-18 13:45:10'),(27,3,4,5,'2026-10-08','','2026-12-18 13:45:10'),(28,4,2,2,'2026-11-20','Задание выполнено с незначительными замечаниями.','2026-12-18 13:45:10'),(29,4,3,4,'2026-09-24','','2026-12-18 13:45:10'),(30,4,5,5,'2026-09-13','','2026-12-18 13:45:10'),(31,4,7,5,'2026-09-27','','2026-12-18 13:45:10'),(32,4,6,2,'2026-09-15','Активная работа на занятии.','2026-12-18 13:45:10'),(33,4,4,4,'2026-11-16','','2026-12-18 13:45:10'),(34,4,1,5,'2026-09-21','','2026-12-18 13:45:10'),(35,5,2,4,'2026-10-11','','2026-12-18 13:45:10'),(36,5,3,4,'2026-10-14','Активная работа на занятии.','2026-12-18 13:45:10'),(37,5,5,5,'2026-10-10','','2026-12-18 13:45:10'),(38,5,7,3,'2026-11-10','','2026-12-18 13:45:10'),(39,5,6,3,'2026-10-15','','2026-12-18 13:45:10'),(40,5,4,4,'2026-10-02','Практическое задание выполнено полностью.','2026-12-18 13:45:10'),(41,5,1,4,'2026-11-13','','2026-12-18 13:45:10'),(42,5,8,4,'2026-11-08','Итоговая работа по разделу.','2026-12-18 13:45:10'),(43,6,2,3,'2026-10-16','Требуется доработка решения.','2026-12-18 13:45:10'),(44,6,3,3,'2026-09-17','Активная работа на занятии.','2026-12-18 13:45:10'),(45,6,5,3,'2026-11-14','','2026-12-18 13:45:10'),(46,6,7,5,'2026-11-06','','2026-12-18 13:45:10'),(47,6,6,5,'2026-11-13','','2026-12-18 13:45:10'),(48,6,4,4,'2026-10-04','','2026-12-18 13:45:10'),(49,7,2,3,'2026-12-04','Ответ на семинаре.','2026-12-18 13:45:10'),(50,7,3,4,'2026-12-01','','2026-12-18 13:45:10'),(51,7,5,4,'2026-11-12','','2026-12-18 13:45:10'),(52,7,7,5,'2026-09-15','Требуется доработка решения.','2026-12-18 13:45:10'),(53,7,6,4,'2026-09-07','Лабораторная работа защищена.','2026-12-18 13:45:10'),(54,7,4,5,'2026-09-11','','2026-12-18 13:45:10'),(55,7,1,5,'2026-10-07','Активная работа на занятии.','2026-12-18 13:45:10'),(56,8,2,5,'2026-09-23','','2026-12-18 13:45:10'),(57,8,3,3,'2026-11-19','','2026-12-18 13:45:10'),(58,8,5,3,'2026-10-29','Контрольная работа.','2026-12-18 13:45:10'),(59,8,7,4,'2026-10-22','Активная работа на занятии.','2026-12-18 13:45:10'),(60,8,6,3,'2026-09-13','','2026-12-18 13:45:10'),(61,8,4,2,'2026-09-19','Итоговая работа по разделу.','2026-12-18 13:45:10'),(62,8,1,3,'2026-09-20','Требуется доработка решения.','2026-12-18 13:45:10'),(63,8,8,4,'2026-09-24','Ответ на семинаре.','2026-12-18 13:45:10'),(64,10,2,2,'2026-09-16','Контрольная работа.','2026-12-18 13:45:10'),(65,10,3,5,'2026-11-15','','2026-12-18 13:45:10'),(66,10,5,2,'2026-10-07','Активная работа на занятии.','2026-12-18 13:45:10'),(67,10,7,4,'2026-10-28','','2026-12-18 13:45:10'),(68,10,6,2,'2026-09-07','','2026-12-18 13:45:10'),(69,10,4,5,'2026-11-04','Активная работа на занятии.','2026-12-18 13:45:10'),(70,11,2,5,'2026-10-14','Лабораторная работа защищена.','2026-12-18 13:45:10'),(71,11,3,4,'2026-11-15','Итоговая работа по разделу.','2026-12-18 13:45:10'),(72,11,5,5,'2026-11-20','','2026-12-18 13:45:10'),(73,11,7,3,'2026-11-13','Контрольная работа.','2026-12-18 13:45:10'),(74,11,6,3,'2026-09-15','','2026-12-18 13:45:10'),(75,11,4,4,'2026-10-07','Требуется доработка решения.','2026-12-18 13:45:10'),(76,11,1,4,'2026-09-12','','2026-12-18 13:45:10'),(77,12,2,4,'2026-11-20','','2026-12-18 13:45:10'),(78,12,3,5,'2026-10-10','Итоговая работа по разделу.','2026-12-18 13:45:10'),(79,12,5,5,'2026-10-27','Ответ на семинаре.','2026-12-18 13:45:10'),(80,12,7,4,'2026-09-16','Контрольная работа.','2026-12-18 13:45:10'),(81,12,6,5,'2026-10-04','','2026-12-18 13:45:10'),(82,12,4,5,'2026-10-21','','2026-12-18 13:45:10'),(83,12,1,3,'2026-10-24','Активная работа на занятии.','2026-12-18 13:45:10'),(84,12,8,3,'2026-12-06','Лабораторная работа защищена.','2026-12-18 13:45:10'),(85,13,2,2,'2026-11-16','Контрольная работа.','2026-12-18 13:45:10'),(86,13,3,2,'2026-09-24','Контрольная работа.','2026-12-18 13:45:10'),(87,13,5,3,'2026-09-26','Требуется доработка решения.','2026-12-18 13:45:10'),(88,13,7,4,'2026-10-03','','2026-12-18 13:45:10'),(89,13,6,2,'2026-11-10','','2026-12-18 13:45:10'),(90,13,4,3,'2026-09-13','Задание выполнено с незначительными замечаниями.','2026-12-18 13:45:10'),(91,14,2,3,'2026-09-12','Практическое задание выполнено полностью.','2026-12-18 13:45:10'),(92,14,3,4,'2026-10-10','Активная работа на занятии.','2026-12-18 13:45:10'),(93,14,5,4,'2026-10-31','','2026-12-18 13:45:10'),(94,14,7,5,'2026-12-04','','2026-12-18 13:45:10'),(95,14,6,4,'2026-10-24','','2026-12-18 13:45:10'),(96,14,4,5,'2026-09-23','Итоговая работа по разделу.','2026-12-18 13:45:10'),(97,14,1,3,'2026-09-12','','2026-12-18 13:45:10'),(98,15,2,5,'2026-10-08','','2026-12-18 13:45:10'),(99,15,3,4,'2026-11-17','','2026-12-18 13:45:10'),(100,15,5,4,'2026-11-25','','2026-12-18 13:45:10'),(101,15,7,2,'2026-10-07','','2026-12-18 13:45:10'),(102,15,6,2,'2026-09-29','','2026-12-18 13:45:10'),(103,15,4,5,'2026-10-19','','2026-12-18 13:45:10'),(104,15,1,4,'2026-12-01','','2026-12-18 13:45:10'),(105,15,8,3,'2026-10-11','Контрольная работа.','2026-12-18 13:45:10');
/*!40000 ALTER TABLE `grades` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `groups`
--

DROP TABLE IF EXISTS `groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `groups` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `course` tinyint NOT NULL DEFAULT '1',
  `faculty` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  CONSTRAINT `chk_groups_course` CHECK ((`course` between 1 and 4))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `groups`
--

LOCK TABLES `groups` WRITE;
/*!40000 ALTER TABLE `groups` DISABLE KEYS */;
INSERT INTO `groups` VALUES (1,'ИСП-21',2,'Информационные системы и программирование'),(2,'ИСП-22',2,'Информационные системы и программирование'),(3,'ИСП-23',3,'Информационные системы и программирование');
/*!40000 ALTER TABLE `groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `students`
--

DROP TABLE IF EXISTS `students`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `students` (
  `id` int NOT NULL AUTO_INCREMENT,
  `full_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `group_id` int NOT NULL,
  `record_book` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `record_book` (`record_book`),
  KEY `idx_students_group` (`group_id`),
  CONSTRAINT `fk_students_group` FOREIGN KEY (`group_id`) REFERENCES `groups` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `students`
--

LOCK TABLES `students` WRITE;
/*!40000 ALTER TABLE `students` DISABLE KEYS */;
INSERT INTO `students` VALUES (1,'Алексеева Мария Сергеевна',1,'2026001','alekseeva@example.ru','2026-12-18 13:45:10'),(2,'Белов Артём Игоревич',1,'2026002','belov@example.ru','2026-12-18 13:45:10'),(3,'Волкова Дарья Павловна',1,'2026003','volkova@example.ru','2026-12-18 13:45:10'),(4,'Громов Никита Алексеевич',1,'2026004','gromov@example.ru','2026-12-18 13:45:10'),(5,'Дмитриева Полина Олеговна',1,'2026005','dmitrieva@example.ru','2026-12-18 13:45:10'),(6,'Егоров Максим Витальевич',2,'2026006','egorov@example.ru','2026-12-18 13:45:10'),(7,'Жукова Анна Андреевна',2,'2026007','zhukova@example.ru','2026-12-18 13:45:10'),(8,'Зайцев Кирилл Романович',2,'2026008','zaytsev@example.ru','2026-12-18 13:45:10'),(9,'Бокарева Елизавета Денисовна',2,'2026009','bokareva@example.ru','2026-12-18 13:45:10'),(10,'Козлов Даниил Сергеевич',2,'2026010','kozlov@example.ru','2026-12-18 13:45:10'),(11,'Лебедева Софья Максимовна',3,'2026011','lebedeva@example.ru','2026-12-18 13:45:10'),(12,'Морозов Владислав Ильич',3,'2026012','morozov@example.ru','2026-12-18 13:45:10'),(13,'Никитина Алиса Евгеньевна',3,'2026013','nikitina@example.ru','2026-12-18 13:45:10'),(14,'Орлов Тимур Александрович',3,'2026014','orlov@example.ru','2026-12-18 13:45:10'),(15,'Павлова Ксения Игоревна',3,'2026015','pavlova@example.ru','2026-12-18 13:45:10');
/*!40000 ALTER TABLE `students` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'student_performance'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-18 13:54:02
