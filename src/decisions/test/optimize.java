/* --------------------------------------------------------------------------
 * File: Diet.java   
 * Version 20.1.0  
 * --------------------------------------------------------------------------
 * Licensed Materials - Property of IBM
 * 5725-A06 5725-A29 5724-Y48 5724-Y49 5724-Y54 5724-Y55 5655-Y21
 * Copyright IBM Corporation 2001, 2020. All Rights Reserved.
 *
 * US Government Users Restricted Rights - Use, duplication or
 * disclosure restricted by GSA ADP Schedule Contract with
 * IBM Corp.
 * --------------------------------------------------------------------------
 *
 * Reads data for a dietary problem, builds the model, and solves it.
 *
 * Input data:
 * foodMin[j]          minimum amount of food j to use
 * foodMax[j]          maximum amount of food j to use 
 * foodCost[j]         cost for one unit of food j
 * nutrMin[i]          minimum amount of nutrient i
 * nutrMax[i]          maximum amount of nutrient i
 * nutrPerFood[i][j]   nutrition amount of nutrient i in food j
 *
 * Modeling variables:
 * buy[j]              amount of food j to purchase
 *
 * Objective:
 * minimize sum(j) buy[j] * foodCost[j]
 *
 * Constraints:
 * forall foods i: nutrMin[i] <= sum(j) buy[j] * nutrPer[i][j] <= nutrMax[j]
 *
 * Options:
 * - build the model by column, rather than by row
 * - restrict to selecting integral food quantities
 * - create a multi-objective model
 *
 * See the usage message for more details.
 */
package org.fog.vmmobile;

import ilog.concert.*;
import ilog.cplex.*;
import ilog.cplex.IloCplex.MultiObjIntInfo;
import ilog.cplex.IloCplex.MultiObjLongInfo;
import ilog.cplex.IloCplex.MultiObjNumInfo;
import java.io.*;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Arrays;

import org.fog.vmmobile.SnapshotManager;
import org.apache.commons.math3.util.Precision;
import org.cloudbus.cloudsim.core.CloudSim;
import org.fog.vmmobile.SnapShot;

public class MobFogOptimize2 {

   /**
    *  Print a usage message to stderr and abort.
    */
	//https://stackoverflow.com/questions/17872037/cplex-java-multidimensional-decision-variable-minimization


   public static void main(String[] args) throws Exception {
      // Read the data.
      SnapShot snap = SnapshotManager.read("snaps/42000.0-snap.txt");
      int d_size = snap.transmission_delay.length;
      int[] node_migrate_result = new int[d_size];
      System.setOut(new PrintStream(new FileOutputStream("mobfog")));

      node_migrate_result =	  solve(snap);
      
      System.out.printf("Final Result%n");
      for (int i = 0; i < d_size; i++) {
   	   		System.out.printf("User %d: Node:%d %n", i, node_migrate_result[i]);
      }
   }

   	public static int[] solve(SnapShot snap) throws Exception{
        // Set default arguments
        IloNumVarType varType = IloNumVarType.Int;
        
   		IloCplex cplex = new IloCplex();
        try {    	 
           int d_size = snap.transmission_delay.length;
           int n_size = snap.transmission_delay[0].length;
           
           // Build model
           IloNumVar[][] util =  new IloNumVar[d_size][n_size];
           for(int i=0; i<d_size; i++){
          	 util[i] = cplex.numVarArray(n_size, 0.0, 1.0,
                       IloNumVarType.Bool);
           }
           IloObjective diff_delay= cplex.maximize();
           diff_delay.setName("diff_delay");


           
           int[] node_used = new int[d_size];
           int[] node_migrate_result = new int[d_size];
           int[] utilization_result  = new int[d_size];
           
           double[] current_delay = new double[d_size];
           double[][] next_delay = new double[d_size][n_size];
           double[][] total_delay = new double[d_size][n_size];
           double[][] power_diff = new double[d_size][n_size];
           
           
           for (int i = 0; i < d_size; i++) {
               for (int j = 0; j < n_size; j++) {
              	 if (snap.utility_matrix[i][j] == 1) {
              		 node_used[i] = j;
              	 }
               }
           }
           
           IloLinearNumExpr obj = cplex.linearNumExpr();
           for (int i = 0; i < d_size; i++) {
             for (int j = 0; j < n_size; j++) {
            	 
      	   	   	 double[] returns = get_state_probs(snap.current_state[node_used[i]]);
      	   	   	 double[] returns_trans = get_state_probs_trans(snap.current_state[node_used[i]],
      	   			   										  snap.downlinkBandwidth_original[node_used[i]]);
          	   
  	   	   		 double prob_1 		= returns[0];
  	   	   		 double new_cpuFreq_1  = returns[1];
                 double prob_2 		= returns[2];
                 double new_cpuFreq_2  = returns[3];
                 
                 double prob_trans_1 = returns_trans[0];
  	   	   		 double new_downBW_1 = returns_trans[1];
                 double prob_trans_2 = returns_trans[2];
                 double new_downBW_2 = returns_trans[3];
                 
                 double comp_current =0;
                 double trans_current =0;
                 
                 //------------current step------------------//
                 current_delay[i] = 
              		   snap.transmission_delay[i][node_used[i]] ;//propagation
                 
                 //comp_current  =(batch_size/new_mips_1)*prob_1;
                 comp_current  = ((snap.message_size[i]*snap.computation_intensity[i]) / (new_cpuFreq_1* 1000000000L))*prob_1;
                 comp_current *= 1000;
         		
                 trans_current = (snap.message_size[i]/new_downBW_1)*prob_trans_1+
                		 		 (snap.message_size[i]/snap.uplinkBandwidth[i]);
                 trans_current *= 1000;
                 
                 
                 current_delay[i] += comp_current + trans_current;
                 //current_delay[i]*=(1/snap.freq[i]);
                 
                 //------------next step-------------//
             	 returns = get_state_probs(snap.current_state[j]);
             	 returns_trans = get_state_probs_trans(snap.current_state[j],
								  snap.downlinkBandwidth_original[j]);
             	 
             	  double comp_next =0;
             	  double trans_next =0;
             	  prob_1 	  = returns[0];
             	  new_cpuFreq_1  = returns[1];
             	  prob_2 	  = returns[2];
             	  new_cpuFreq_2  = returns[3];
                                
             	  prob_trans_1 = returns_trans[0];
  	   	   		  new_downBW_1 = returns_trans[1];
                  prob_trans_2 = returns_trans[2];
                  new_downBW_2 = returns_trans[3];
             	  
                 next_delay[i][j] =
            				snap.transmission_delay[i][j];//propagation
                 
                 //comp_next = (batch_size/new_mips_1)*prob_1;
                 comp_next  = ((snap.message_size[i]*snap.computation_intensity[i]) / (new_cpuFreq_1* 1000000000L))*prob_1;
                 comp_next *= 1000;
                 
                 trans_next = (snap.message_size[i]/new_downBW_1)*prob_trans_1+
        		 		 	  (snap.message_size[i]/snap.uplinkBandwidth[i]);
                 trans_next *= 1000;
                 
                 next_delay[i][j] += comp_next + trans_next;
                 //next_delay[i][j]*=(1/snap.freq[i]);
                 
                 //--------total delay---------------//
                 total_delay[i][j] = snap.weight[i] * ( (current_delay[i] - next_delay[i][j]));//*((1000.0*(1/snap.freq[i]))/30.2)); 
                 power_diff[i][j] = snap.power_node[node_used[i]] - snap.power_node[j];
                 
             }
             	obj.add(cplex.scalProd(total_delay[i], util[i]));           	
           }
           
           //each node receives 1 device
           for (int j = 0; j < n_size; j++) {
          	 IloNumExpr sum_vectors = cplex.numExpr();
          	 for (int i = 0; i < d_size; i++) {
          		 sum_vectors = cplex.sum(sum_vectors,util[i][j]);
               }
          	 cplex.addLe(sum_vectors, 1.0);
           }
           
           //each device goes to 1 node
           for (int i = 0; i < d_size; i++) {
          	 cplex.addEq(cplex.sum(util[i]), 1.0);
           }
           
           //ping-pong constrain
          for (int i = 0; i < d_size; i++) {
        	   for (int j = 0; j < n_size; j++) {
        		   if(total_delay[i][j]!=0) {
        			   /*cplex.add(cplex.or(cplex.ge(cplex.prod(util[i][j], total_delay[i][j]),5), 
    	        			   cplex.eq(cplex.prod(util[i][j], total_delay[i][j]),0)));*/
        			   
        			   cplex.add(cplex.ge(cplex.prod(util[i][j], total_delay[i][j]),cplex.prod(util[i][j],CloudSim.ping_pong)));
        		   }
        	   }
           }

           
           
           //memory constraint
          for (int j = 0; j < n_size; j++) {
          	 IloNumExpr sum_vectors = cplex.numExpr();
          	 for (int i = 0; i < d_size; i++) {
          		 sum_vectors = cplex.sum(sum_vectors,cplex.prod(util[i][j], snap.memory_device_req[i]) );
               }
          	 cplex.addLe(sum_vectors, snap.memory_node_available[j]);
           }
           
           
           //energy constraints
          /*for (int i = 0; i < d_size; i++) {
          	 for (int j = 0; j < n_size; j++) {
          		if(total_delay[i][j]!=0) {
          			IloNumExpr energy_vector = cplex.prod(util[i][j], snap.power_node[j]*(next_delay[i][j]/1000.0));
          		cplex.addLe(energy_vector,snap.required_device_energy_snap[i]);
          		}
          	 }
          	
           }*/
           
          //deadline constraints
          for (int i = 0; i < d_size; i++) {
          	 for (int j = 0; j < n_size; j++) {
          		if(total_delay[i][j]!=0) {
          			//deadline in secs , next delay in msec
          			IloNumExpr deadline_vector = cplex.prod(util[i][j], (next_delay[i][j]/1000.0));
          			cplex.addLe(deadline_vector,snap.deadline[i]);
          		}
          	 }
           }
           
           diff_delay.setExpr(obj);
           diff_delay.setSense(IloObjectiveSense.Maximize);
           
           IloObjective power_max = cplex.maximize();
           power_max.setName("power_max");
           // Optionally, create a second objective.
       	 //createMultiObj(cplex, util,power_diff, diff_delay, power_max);
       	 
       	 cplex.add(diff_delay);
       	
           // Write a copy of the problem to a file.
           cplex.exportModel("Diet.java.lp");

           
           long startTime = System.nanoTime();
           // Solve model
           if ( !cplex.solve() ) {
        	   /*for (int i = 0; i < d_size; i++) {
	               for (int j = 0; j < n_size; j++) {
	                	   System.out.println("node= "+ j + " "+total_delay[i][j] + 
	                			   			  " next_delay= "+ next_delay[i][j]+
	                			   			  " energy= " + snap.power_node[j]*next_delay[i][j]/1000.0+
	                	   						" mem= "+ snap.memory_node_available[j]);
	            	   
	               }
	    	   }*/
        	   throw new IloException("Failed to optimize");
           }
           long stopTime = System.nanoTime();
           //CloudSim.decision_elapsed_time.add((double)(stopTime - startTime)/ 1_000_000_000);

           

           // Print the solution status.

           System.out.println();
           System.out.println("Solution status = " + cplex.getStatus());

           // Print the objective value(s).
          System.out.printf("Solution value = %f%n", cplex.getObjValue());
          System.out.println();
          printSolutionStats(cplex);
           
           System.out.println();
           System.out.printf("Original nodes:%n");
           for (int i = 0; i < d_size; i++) {
               for (int j = 0; j < n_size; j++) {
              	 if(snap.utility_matrix[i][j] == 1) {
                       System.out.printf("User %d: Node = %d  Used = 1%n", i,j);
              	 }
               }
           }
           System.out.println();
           
           System.out.printf("Migrate to:%n");
           boolean migration_occurs = false;
           // Print the solution values.
           double value = 0;
           for (int i = 0; i < d_size; i++) {
               for (int j = 0; j < n_size; j++) {
              	 value = cplex.getValue(util[i][j]);
              	 //for the case of
              	 //1.0000000000000004	
              	
              	//System.out.printf("User %d: Node = %d  Used = %f%n", i,j, value);
              	 if(Precision.round(value,5) == 1) {
                       System.out.printf("User %d: Node = %d  Used = %f%n", i,j, value);
                       utilization_result[i] = j;
                       if(node_used[i] != j) {
                    	   node_migrate_result[i] = j;
                    	   migration_occurs = true;
                       }
                       else {
                    	   node_migrate_result[i] = -1;
                       }
              	 }
               }
           }
           
           
           if(migration_occurs) {
	           for (int i = 0; i < d_size; i++) {
	        	   System.out.println("device= "+ (i+1) );
	               for (int j = 0; j < n_size; j++) {
	            	   if(node_migrate_result[i] == j) {
	                	   System.out.println("#node#= "+ j + " "+total_delay[i][j] + 
	                			   			  " @current_delay= "+ current_delay[i]+
	                			   			  " next_delay= "+ next_delay[i][j]+
	                			   			  " state= " + snap.current_state[j]+
	                			   			  " enerrgy_req= " + snap.required_device_energy_snap[i]+
	                			   			" energy= " + snap.power_node[j]*next_delay[i][j]/1000.0+
	                	   					  " mem= "+ snap.memory_node_available[j]);
	            	   }
	            	   else {
	            		   System.out.println("node= "+ j + " "+total_delay[i][j] + 
	            				   " @current_delay= "+ current_delay[i]+
	            				   " next_delay= "+ next_delay[i][j]+
	            				   " state= " + snap.current_state[j]+
	            				   " enerrgy_req= " + snap.required_device_energy_snap[i]+
	     			   			  " energy= " + snap.power_node[j]*next_delay[i][j]/1000.0+
	     			   			   " mem= "+ snap.memory_node_available[j]);                	   }
	               }
	    	   }
          }
           
           snap.result = node_migrate_result;
           snap.utilization_result = utilization_result;
           snap.total_delay = total_delay;
           //snap.propagation_diff =  propagation_diff;
           //snap.computation_diff = computation_diff;
           
           /*try {
				//System.out.println("#snap saved to#: "+ "snaps/"+CloudSim.folder_path +CloudSim.clock()+"-snap.txt" );
				
				SnapshotManager.save("10users-3ping_3/" +CloudSim.simulation_name+CloudSim.clock()+"-snap.txt", snap);
			} catch (Exception e1) {
				Path path = Paths.get("10users-3ping_3/");
			    Files.createDirectories(path);
			    
				SnapshotManager.save("10users-3ping_3/" +CloudSim.simulation_name+CloudSim.clock()+"-snap.txt", snap);

				e1.printStackTrace();
			}*/
           
           return node_migrate_result;
        }
        finally {
           cplex.end();
        }
   	}
   	
   	
private static void createMultiObj(IloCplex cplex, IloNumVar[][] util, 
								   double[][] power_diff, 
								   IloObjective diff_delay, IloObjective power_min) {
	
	int d_size = util.length;
    IloLinearNumExpr obj;
	try {
		obj = cplex.linearNumExpr();
		for (int i = 0; i < d_size; i++) {
	        obj.add(cplex.scalProd(power_diff[i], util[i])); 
	    }
	
    

    // Set up the second objective so that it maximizes the sum of the
    // binary variables.
    power_min.setExpr(obj);//same as before when indicator vars are disabled
    //variety.setExpr(cplex.sum(varUsed));
    power_min.setSense(IloObjectiveSense.Maximize);

    // Create an array of objectives:
    // - the first objective minimizes the cost
    // - the second objective maximizes the variety
    IloNumExpr[] objArray = new IloNumExpr[] {
  	 diff_delay.getExpr(),
  	power_min.getExpr()
    };

    // Use a negative weight to maximize the second objective. The
    // objective senses of all objective functions must match. Hence, we
    // have to formulate max(sum) as min(-sum).
    double[] weights = new double[] { -1.0, -1.0 };

    // Adjust priorities such that we optimize the first objective
    // first (i.e., give it a higher priority).
    int[] priorities = new int[] { 2, 1 };

    // Allow a small degradation in the first objective.
    double[] absTols = new double[] { 0.5, 0.0 };
    double[] relTols = new double[] { 0.0, 0.0 };

    // Add the lexicographic objective to the model.
    cplex.add(cplex.minimize(cplex.staticLex(objArray, weights,
                                             priorities, absTols,
                                             relTols, "staticLex1")));
	} catch (IloException e) {
		e.printStackTrace();
	}
	}

private static double[] get_state_probs(String current_state) {
	double[] returns = new double[4];
		if(current_state.equals("A")) {
			returns[0] = 0.7;//prob
			returns[1] = (25/2) * 0.5;//mips
			
			returns[2] = 0.3;//prob
			returns[3] = (25/2)* 1.5;//mips
			
			/*if( nextRandom <= 0.7 ) {
				this.state_step = "B";
				this.current_mips = (long)(this.current_mips*0.1);
			}
			else {//0.3
				this.state_step = "C";
				this.current_mips = (long)(this.current_mips*2.0);
			}*/
		}
		else if(current_state.equals("B")) {
			returns[0] = 0.7;//prob
			returns[1] = (25/2)*0.5;//mips
			
			returns[2] = 0.3;//prob
			returns[3] = (25/2);//mips
			
			/*if( nextRandom <= 0.8 ) {
				//stay at B
			}
			else {//0.2 --> return to A
				this.state_step = "A";
				this.current_mips = (long)(this.current_mips*(1/0.1)); //---> 1/0.3
			}*/
		}
		else if(current_state.equals("C")) {
			returns[0] = 0.9;//prob
			returns[1] = (25/2)*1.5;//mips
			
			returns[2] = 0.1;//prob
			returns[3] = (25/2);//mips
			/*if( nextRandom <= 0.9 ) {
				//stay at C
			}
			else {//0.1 --> return to A
				this.state_step = "A";
				this.current_mips = (long)(this.current_mips*(1/2.0)); //---> 1/0.5
			}*/
		}
	return returns;
}

private static double[] get_state_probs_trans(String current_state,double downlinkBandwidth_original) {
	double[] returns = new double[4];
		if(current_state.equals("A")) {
			returns[0] = 0.7;//prob
			returns[1] = downlinkBandwidth_original * 0.2;//mips
			
			returns[2] = 0.3;//prob
			returns[3] = downlinkBandwidth_original* 0.5;//mips
			
			/*if( nextRandom <= 0.7 ) {
				this.state_BW_step = "B";
				this.latency_factor = 0.2;
				this.uplinkBandwidth = (double)(this.uplinkBandwidth*0.2);
				this.downlinkBandwidth = (double)(this.downlinkBandwidth*0.2);
			}
			else {//0.3
				this.state_BW_step = "C";
				this.latency_factor = 0.5;
				this.uplinkBandwidth = (double)(this.uplinkBandwidth*0.5);
				this.downlinkBandwidth = (double)(this.downlinkBandwidth*0.5);
			}*/
		}
		else if(current_state.equals("B")) {
			returns[0] = 0.7;//prob
			returns[1] = downlinkBandwidth_original*0.2;//mips
			
			returns[2] = 0.3;//prob
			returns[3] = downlinkBandwidth_original;//mips
			
			/*if( nextRandom <= 0.7 ) {
				//stay at B
				this.latency_factor = 1;
			}
			else {//0.3 --> return to A
				this.state_BW_step = "A";
				this.latency_factor = (1/0.2);
				this.uplinkBandwidth = (double)(this.uplinkBandwidth*(1/0.2)); //---> 1/0.3
				this.downlinkBandwidth = (double)(this.downlinkBandwidth*(1/0.2));
			}*/
		}
		else if(current_state.equals("C")) {
			returns[0] = 0.9;//prob
			returns[1] = downlinkBandwidth_original*1;//mips
			
			returns[2] = 0.1;//prob
			returns[3] = downlinkBandwidth_original;//mips
			/*if( nextRandom <= 0.9 ) {
				//stay at C
				this.latency_factor = 1;
			}
			else {//0.1 --> return to A
				this.state_BW_step = "A";
				this.latency_factor = (1/0.5);
				this.uplinkBandwidth = (double)(this.uplinkBandwidth*(1/0.5)); //---> 1/0.5
				this.downlinkBandwidth = (double)(this.downlinkBandwidth*(1/0.5));
			}*/
		}
	return returns;
}

}

