// java-kind: library

package com.example;

public class LocalsNotFields {
    private int field01;
    private int field02;
    private int field03;
    private int field04;
    private int field05;
    private int field06;
    private int field07;
    private int field08;
    private int field09;
    private int field10;

    LocalsNotFields(int first, int second) {
        field01 = first;
        field02 = second;
    }

    void work(int first, int second) {
        int local01 = first;
        int local02 = second;
        int local03 = local01 + local02;
        field03 = local03;
    }
}
