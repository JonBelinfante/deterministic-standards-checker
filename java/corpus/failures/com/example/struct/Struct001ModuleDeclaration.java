// java-kind: library
// A module declaration in a file that is not an ordinary compilation unit.

/**
 * The module of the billing code. It needs the logging module and offers one package.
 */
module com.example.billing {
  requires java.logging;
  requires transitive java.sql;

  exports com.example.billing;
  exports com.example.billing.invoices;
  opens com.example.billing.invoices;
}
