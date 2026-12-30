// java-kind: library

package com.example;

public class QualifiedNameReceiver {
    public byte[] run(Order order) {
        return order.name.getBytes();
    }

    private static final class Order {
        private String name;
    }
}
