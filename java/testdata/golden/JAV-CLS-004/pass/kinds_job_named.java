// java-kind: library

package com.example;

public class OrderPricer {
    interface PriceSource {
    }

    enum PriceKind {
        FIRST
    }

    record PriceLine(int size) {
    }

    @interface PriceMark {
    }

    void price() {
        class LocalPricer {
        }
    }
}
