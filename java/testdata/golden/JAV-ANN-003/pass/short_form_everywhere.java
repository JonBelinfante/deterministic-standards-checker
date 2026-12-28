// java-kind: library

package com.example;

/** Holder. */
@Named("holder")
public class ShortFormEverywhere {
    @Named("count")
    private int count;

    /** Runs. */
    @Named("run")
    public void run(@Named("name") String name) {
        @Named("local") int local = 0;
    }
}
