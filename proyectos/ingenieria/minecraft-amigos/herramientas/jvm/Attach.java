public class Attach {
  public static void main(String[] a) throws Exception {
    var vm = com.sun.tools.attach.VirtualMachine.attach(a[0]);
    vm.loadAgent(a[1], a[2]);
    vm.detach();
    System.out.println("cargado");
  }
}
