// java-kind: library

package com.example;

import java.util.Optional;

public class OptionalChain {
    public boolean ready(Order order) {
        return Optional.ofNullable(order)
                .map(Order::customer)
                .map(Customer::address)
                .isPresent();
    }
}
