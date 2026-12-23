// java-kind: library

package com.example;

public record CanonicalConstructorExempt(
        int first,
        int second,
        int third,
        int fourth,
        int fifth,
        int sixth) {
    public CanonicalConstructorExempt(
            int first,
            int second,
            int third,
            int fourth,
            int fifth,
            int sixth) {
        this.first = first;
        this.second = second;
        this.third = third;
        this.fourth = fourth;
        this.fifth = fifth;
        this.sixth = sixth;
    }
}
