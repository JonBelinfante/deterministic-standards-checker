package com.example;

public class NoKindLine {
    public boolean ready(Order order) {
        return order != null && order.customer() != null;
    }
}
