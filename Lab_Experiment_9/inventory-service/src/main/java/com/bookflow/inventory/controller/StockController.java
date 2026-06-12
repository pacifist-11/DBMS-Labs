package com.bookflow.inventory.controller;

import com.bookflow.inventory.model.BookStock;
import com.bookflow.inventory.repository.StockRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/inventory")
public class StockController {

    @Autowired
    private StockRepository stockRepository;

    // GET /inventory/{id} : Get available stock quantity for a book
    @GetMapping("/{id}")
    public ResponseEntity<BookStock> getInventory(@PathVariable("id") Long bookId) {
        // If not found in database, dynamically seed a stock value of 10 copies for easy testing/demo
        BookStock stock = stockRepository.findByBookId(bookId)
            .orElseGet(() -> stockRepository.save(new BookStock(bookId, 10)));
        
        return new ResponseEntity<>(stock, HttpStatus.OK);
    }

    // Helper POST endpoint to manually set/initialize stock for testing
    @PostMapping
    public ResponseEntity<BookStock> setStock(@RequestBody BookStock newStock) {
        BookStock stock = stockRepository.findByBookId(newStock.getBookId())
            .map(existing -> {
                existing.setQuantity(newStock.getQuantity());
                return stockRepository.save(existing);
            })
            .orElseGet(() -> stockRepository.save(newStock));
        return new ResponseEntity<>(stock, HttpStatus.CREATED);
    }
}
