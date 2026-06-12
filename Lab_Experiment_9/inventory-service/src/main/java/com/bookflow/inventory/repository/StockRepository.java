package com.bookflow.inventory.repository;

import com.bookflow.inventory.model.BookStock;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.Optional;

public interface StockRepository extends JpaRepository<BookStock, Long> {
    Optional<BookStock> findByBookId(Long bookId);
}
