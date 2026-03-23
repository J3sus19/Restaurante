using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace Restaurante
{
    public class Cuenta
    {
        Mesa15 cuenta_1 = new Mesa15();
        Mesa18 cuenta_2 = new Mesa18();
        Mesa24 cuenta_3 = new Mesa24();
        public Cuenta()
        {
            int menu = 1;
            while (menu > 0) 
            {
                Console.WriteLine("*Existen 3 cuentas*");
                Console.WriteLine("Ingrese el número de cuenta al que desea ingresar");
                menu = int.Parse(Console.ReadLine());
                switch(menu)
                {
                    case 1:
                        Console.WriteLine("Cuenta 1");
                        Cuenta_1();
                        break;

                    case 2:
                        Console.WriteLine("Cuenta 2");
                        Cuenta_2();
                        break;

                    case 3:
                        Console.WriteLine("Cuenta 3");
                        Cuenta_3();
                        break;

                    default:
                        Console.WriteLine("#Ingrese un número valido#");
                        break;



                }
            }
        }
        public void Cuenta_1()
        {
            Console.WriteLine("**Cuenta 1**\n");
            cuenta_1.Mesa_15();
        }
        public void Cuenta_2()
        {
            Console.WriteLine("**Cuenta 2**\n");
            cuenta_2.Mesa_18();
        }
        public void Cuenta_3()
        {
            Console.WriteLine("**Cuenta 3**\n");
            cuenta_3.Mesa_24();
        }
    }
}
